"""Shared API clients for Google Drive, YouTube, Meta Graph API, and free Gemini/Translation."""

from __future__ import annotations

import io
import json
import os
import time
from datetime import datetime, timezone, timedelta
from typing import Any

import requests
from deep_translator import GoogleTranslator
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

IST = timezone(timedelta(hours=5, minutes=30))
GRAPH_API_BASE = "https://graph.facebook.com/v21.0"


def now_ist() -> datetime:
    """Return current datetime in Asia/Kolkata (IST)."""
    return datetime.now(IST)


def get_google_credentials(
    refresh_token_env: str = "GOOGLE_REFRESH_TOKEN",
) -> Credentials:
    """Build Google OAuth2 credentials from environment variables (raw refresh token or JSON)."""
    if refresh_token_env != "GOOGLE_REFRESH_TOKEN":
        raw_secret = os.environ.get(refresh_token_env, "").strip()
        if not raw_secret:
            raise RuntimeError(
                f"Missing required YouTube refresh token env var '{refresh_token_env}'; "
                "refusing fallback to GOOGLE_REFRESH_TOKEN to prevent wrong-channel upload."
            )
    else:
        raw_secret = os.environ["GOOGLE_REFRESH_TOKEN"].strip()

    if raw_secret.startswith("{"):
        payload = json.loads(raw_secret)
        refresh_token = str(payload["refresh_token"]).strip()
        client_id = str(payload.get("client_id") or os.environ["GOOGLE_CLIENT_ID"]).strip()
        client_secret = str(payload.get("client_secret") or os.environ["GOOGLE_CLIENT_SECRET"]).strip()
        token_uri = str(payload.get("token_uri") or "https://oauth2.googleapis.com/token").strip()
    else:
        refresh_token = raw_secret
        client_id = os.environ["GOOGLE_CLIENT_ID"]
        client_secret = os.environ["GOOGLE_CLIENT_SECRET"]
        token_uri = "https://oauth2.googleapis.com/token"

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri=token_uri,
        client_id=client_id,
        client_secret=client_secret,
    )
    creds.refresh(Request())
    return creds


def drive_service():
    """Return an authenticated Google Drive v3 service client."""
    return build("drive", "v3", credentials=get_google_credentials("GOOGLE_DRIVE_REFRESH_TOKEN" if os.environ.get("GOOGLE_DRIVE_REFRESH_TOKEN") else "GOOGLE_REFRESH_TOKEN"))


def youtube_service(refresh_token_env: str = "GOOGLE_REFRESH_TOKEN"):
    """Return an authenticated YouTube Data API v3 service client."""
    return build("youtube", "v3", credentials=get_google_credentials(refresh_token_env))


def verify_youtube_channel(
    yt: Any,
    expected_channel_id: str,
    account_slug: str = "",
) -> dict[str, str]:
    """Verify the authenticated YouTube channel matches expected_channel_id before acting."""
    try:
        res = yt.channels().list(part="id,snippet", mine=True).execute()
    except HttpError as exc:
        status = getattr(getattr(exc, "resp", None), "status", None)
        if status == 403 and "insufficient" in str(exc).lower():
            print(
                f"[WARN] Token for '{account_slug or expected_channel_id}' has upload-only scope "
                "(no youtube.readonly); skipping pre-upload channel check."
            )
            return {"id": "", "title": "", "unverified": "upload-only-scope"}
        raise
    items = res.get("items") or []
    if not items:
        raise RuntimeError(
            f"OAuth token for '{account_slug or 'unknown'}' returned no YouTube channel."
        )
    actual_id = str(items[0].get("id") or "").strip()
    actual_title = str((items[0].get("snippet") or {}).get("title") or "").strip()
    if actual_id != expected_channel_id:
        raise RuntimeError(
            f"Channel mismatch for '{account_slug or expected_channel_id}': "
            f"expected {expected_channel_id}, authenticated as {actual_id} ({actual_title}). "
            "Check the configured YouTube refresh token secret."
        )
    return {"id": actual_id, "title": actual_title}


def drive_list_videos(folder_id: str, page_size: int = 20) -> list[dict[str, Any]]:
    """List pending (not yet uploaded) non-trashed video files in a Drive folder, oldest first."""
    service = drive_service()
    query = (
        f"'{folder_id}' in parents and trashed = false "
        "and mimeType contains 'video/'"
    )
    resp = (
        service.files()
        .list(
            q=query,
            fields="files(id, name, mimeType, size, appProperties)",
            orderBy="createdTime asc",
            pageSize=page_size,
        )
        .execute()
    )
    files = resp.get("files", [])
    return [
        f
        for f in files
        if not (f.get("appProperties") or {}).get("uploaded_at")
        and not str(f.get("name", "")).startswith("_branded_")
    ]


def drive_share_public(file_id: str) -> str:
    """Make a Google Drive file publicly readable via link and return direct download URL."""
    service = drive_service()
    service.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader"},
    ).execute()
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def drive_download_file(file_id: str, dest_path: str) -> str:
    """Download a Google Drive file to disk."""
    service = drive_service()
    request = service.files().get_media(fileId=file_id)
    with io.FileIO(dest_path, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dest_path


def drive_delete_file(file_id: str) -> None:
    """Permanently delete a file from Google Drive."""
    service = drive_service()
    service.files().delete(fileId=file_id).execute()


def drive_mark_uploaded(file_id: str) -> None:
    """Tag a Drive file with uploaded_at UTC timestamp so it is skipped and deleted after 1 hour."""
    service = drive_service()
    service.files().update(
        fileId=file_id,
        body={"appProperties": {"uploaded_at": datetime.now(timezone.utc).isoformat()}},
    ).execute()


def drive_cleanup_uploaded_and_trash(max_age_hours: float = 1.0) -> dict[str, Any]:
    """Delete uploaded Drive files older than max_age_hours and empty Drive Trash."""
    service = drive_service()
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    deleted: list[dict[str, str]] = []

    resp = (
        service.files()
        .list(
            q="trashed = false and mimeType contains 'video/'",
            fields="files(id, name, modifiedTime, appProperties)",
            pageSize=100,
        )
        .execute()
    )
    for item in resp.get("files", []):
        props = item.get("appProperties") or {}
        ts_raw = props.get("uploaded_at")
        if not ts_raw and str(item.get("name", "")).startswith("_branded_"):
            ts_raw = item.get("modifiedTime")
        if not ts_raw:
            continue
        ts = datetime.fromisoformat(str(ts_raw).replace("Z", "+00:00"))
        if ts <= cutoff:
            service.files().delete(fileId=item["id"]).execute()
            deleted.append({"id": item["id"], "name": item.get("name", "")})

    trash_emptied = False
    try:
        service.files().emptyTrash().execute()
        trash_emptied = True
    except Exception:
        pass

    return {"deleted_count": len(deleted), "deleted": deleted, "trash_emptied": trash_emptied}


def drive_upload_file(file_path: str, name: str, folder_id: str, mime_type: str = "video/mp4") -> str:
    """Upload a local file to Google Drive and return its file ID."""
    service = drive_service()
    metadata = {"name": name, "parents": [folder_id]}
    media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)
    created = service.files().create(body=metadata, media_body=media, fields="id").execute()
    return str(created["id"])


def drive_get_or_create_folder(folder_name: str) -> str:
    """Find a top-level Google Drive folder by name or create it, returning its folder ID."""
    service = drive_service()
    safe_name = folder_name.replace("'", "\\'")
    resp = (
        service.files()
        .list(
            q=f"name = '{safe_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false",
            fields="files(id, name)",
            pageSize=5,
        )
        .execute()
    )
    files = resp.get("files", [])
    if files:
        return str(files[0]["id"])
    created = (
        service.files()
        .create(
            body={"name": folder_name, "mimeType": "application/vnd.google-apps.folder"},
            fields="id",
        )
        .execute()
    )
    return str(created["id"])


def youtube_upload_video(
    file_path: str,
    title: str,
    description: str,
    default_language: str = "en",
    tags: list[str] | None = None,
    refresh_token_env: str = "GOOGLE_REFRESH_TOKEN",
    expected_channel_id: str | None = None,
) -> dict[str, Any]:
    """Upload a local video file to YouTube without subtitles."""
    yt = youtube_service(refresh_token_env)
    if expected_channel_id:
        verify_youtube_channel(yt, expected_channel_id, refresh_token_env)
    snippet: dict[str, Any] = {
        "title": title[:100],
        "description": description[:5000],
        "defaultLanguage": default_language,
        "defaultAudioLanguage": default_language,
        "categoryId": "22",
    }
    if tags:
        snippet["tags"] = tags

    body = {
        "snippet": snippet,
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()
    uploaded_cid = str((response or {}).get("snippet", {}).get("channelId") or "").strip()
    if expected_channel_id and uploaded_cid and uploaded_cid != expected_channel_id:
        raise RuntimeError(
            f"Upload went to wrong channel '{uploaded_cid}' instead of '{expected_channel_id}' "
            f"(video id: {response.get('id')}). Check secret '{refresh_token_env}'!"
        )
    return response


_PAGE_TOKEN_CACHE: dict[str, str] | None = None


def _load_page_tokens(user_token: str) -> dict[str, str]:
    """Fetch Page Access Tokens from /me/accounts using a Meta User Access Token."""
    global _PAGE_TOKEN_CACHE
    if _PAGE_TOKEN_CACHE is not None:
        return _PAGE_TOKEN_CACHE
    tokens: dict[str, str] = {}
    url: str | None = f"{GRAPH_API_BASE}/me/accounts"
    params: dict[str, str] | None = {
        "fields": "id,access_token",
        "limit": "100",
        "access_token": user_token,
    }
    try:
        while url:
            resp = requests.get(url, params=params, timeout=30)
            if not resp.ok:
                break
            payload = resp.json()
            for item in payload.get("data", []):
                if item.get("id") and item.get("access_token"):
                    tokens[str(item["id"])] = str(item["access_token"])
            url = payload.get("paging", {}).get("next")
            params = None
    except Exception:
        pass
    _PAGE_TOKEN_CACHE = tokens
    return tokens


def _meta_page_token(page_id: str) -> str:
    """Resolve a Page Access Token via META_PAGE_TOKENS_JSON, /me/accounts, or META_ACCESS_TOKEN."""
    tokens_json = os.environ.get("META_PAGE_TOKENS_JSON", "").strip()
    if tokens_json:
        mapping = json.loads(tokens_json)
        if page_id in mapping:
            return mapping[page_id]
    user_token = os.environ["META_ACCESS_TOKEN"]
    page_tokens = _load_page_tokens(user_token)
    return page_tokens.get(page_id, user_token)


def meta_post_facebook_text(page_id: str, message: str) -> dict[str, Any]:
    """Publish a text post to a Facebook Page."""
    token = _meta_page_token(page_id)
    resp = requests.post(
        f"{GRAPH_API_BASE}/{page_id}/feed",
        data={"message": message, "access_token": token},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def meta_post_facebook_photo(
    page_id: str,
    caption: str,
    image_url: str | None = None,
    file_path: str | None = None,
) -> dict[str, Any]:
    """Publish a photo post to a Facebook Page from URL or local file."""
    token = _meta_page_token(page_id)
    url = f"{GRAPH_API_BASE}/{page_id}/photos"
    if file_path:
        with open(file_path, "rb") as fh:
            resp = requests.post(
                url,
                data={"caption": caption, "access_token": token},
                files={"source": (os.path.basename(file_path), fh, "image/jpeg")},
                timeout=60,
            )
    elif image_url:
        resp = requests.post(
            url,
            data={"url": image_url, "caption": caption, "access_token": token},
            timeout=60,
        )
    else:
        raise ValueError("Either image_url or file_path must be provided.")
    if not resp.ok:
        raise RuntimeError(f"Meta API {resp.status_code} on {url}: {resp.text}")
    return resp.json()


def meta_post_facebook_video(
    page_id: str,
    title: str,
    description: str,
    file_url: str | None = None,
    file_path: str | None = None,
) -> dict[str, Any]:
    """Publish a video to a Facebook Page from URL or local file."""
    token = _meta_page_token(page_id)
    url = f"{GRAPH_API_BASE}/{page_id}/videos"
    data = {"title": title, "description": description, "access_token": token}
    if file_path:
        with open(file_path, "rb") as fh:
            resp = requests.post(url, data=data, files={"source": fh}, timeout=300)
    elif file_url:
        data["file_url"] = file_url
        resp = requests.post(url, data=data, timeout=180)
    else:
        raise ValueError("Either file_url or file_path must be provided.")
    resp.raise_for_status()
    return resp.json()


def _wait_ig_container(ig_user_id: str, creation_id: str, token: str, max_wait_s: int = 180) -> None:
    """Poll Instagram media container until FINISHED."""
    deadline = time.time() + max_wait_s
    while time.time() < deadline:
        res = requests.get(
            f"{GRAPH_API_BASE}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=30,
        )
        res.raise_for_status()
        status = res.json().get("status_code")
        if status == "FINISHED":
            return
        if status in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram media container failed with status={status}")
        time.sleep(5)
    raise TimeoutError("Timed out waiting for Instagram media container.")


def meta_publish_instagram_photo(ig_user_id: str, image_url: str, caption: str) -> dict[str, Any]:
    """Publish a photo post to an Instagram Business account."""
    token = os.environ.get("META_IG_ACCESS_TOKEN") or os.environ["META_ACCESS_TOKEN"]
    create_resp = requests.post(
        f"{GRAPH_API_BASE}/{ig_user_id}/media",
        data={"image_url": image_url, "caption": caption, "access_token": token},
        timeout=60,
    )
    create_resp.raise_for_status()
    creation_id = create_resp.json()["id"]
    _wait_ig_container(ig_user_id, creation_id, token, max_wait_s=60)
    pub_resp = requests.post(
        f"{GRAPH_API_BASE}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60,
    )
    pub_resp.raise_for_status()
    return pub_resp.json()


def meta_publish_instagram_reel(ig_user_id: str, video_url: str, caption: str) -> dict[str, Any]:
    """Publish a Reel to an Instagram Business account."""
    token = os.environ.get("META_IG_ACCESS_TOKEN") or os.environ["META_ACCESS_TOKEN"]
    create_resp = requests.post(
        f"{GRAPH_API_BASE}/{ig_user_id}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": token,
        },
        timeout=60,
    )
    create_resp.raise_for_status()
    creation_id = create_resp.json()["id"]
    _wait_ig_container(ig_user_id, creation_id, token, max_wait_s=180)
    pub_resp = requests.post(
        f"{GRAPH_API_BASE}/{ig_user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60,
    )
    pub_resp.raise_for_status()
    return pub_resp.json()


def translate_to_hindi(text: str) -> str:
    """Translate text to Hindi for free via GoogleTranslator, returning original on error."""
    cleaned = text.strip()
    if not cleaned:
        return cleaned
    try:
        return GoogleTranslator(source="auto", target="hi").translate(cleaned) or cleaned
    except Exception:
        return cleaned


def generate_ai_text(prompt: str, fallback: str) -> str:
    """Generate text using free-tier Gemini API if GEMINI_API_KEY is set, else fallback."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return fallback
    try:
        resp = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45,
        )
        resp.raise_for_status()
        candidates = resp.json().get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            if parts and parts[0].get("text"):
                return parts[0]["text"].strip()
    except Exception:
        pass
    return fallback
