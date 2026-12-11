"""전송 전 1차 비밀정보 제거. 모든 개인정보 탐지를 보장하지 않는다."""
from pathlib import PurePosixPath
import re
def sensitive_path(name:str)->bool:
    parts=PurePosixPath(name.replace('\\','/')).parts
    return any(p.lower().startswith('.env') or p.lower() in ('credentials','id_rsa','id_ed25519') or p.lower().endswith(('.pem','.key','.p12','.pfx')) for p in parts)
def redact(text:str)->str:
    text=re.sub(r'-----BEGIN [^-]*PRIVATE KEY-----[\s\S]*?-----END [^-]*PRIVATE KEY-----','[REDACTED PRIVATE KEY]',text)
    text=re.sub(r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b','[REDACTED EMAIL]',text)
    text=re.sub(r'\b(?:sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9_]{8,}|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{16})\b','[REDACTED TOKEN]',text)
    text=re.sub(r'(?i)(bearer\s+)[A-Za-z0-9._~+/-]+',r'\1[REDACTED TOKEN]',text)
    text=re.sub(r'(?im)((?:api[_-]?key|secret|password|token)\s*["\']?\s*[:=]\s*)[^\r\n]+',r'\1[REDACTED VALUE]',text)
    return text
