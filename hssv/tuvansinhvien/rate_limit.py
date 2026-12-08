"""
Tiện ích giới hạn tần suất yêu cầu (Rate Limiting) dựa trên Django Cache.
(Tuần 6: Phạm Hoàng Thái Tuấn thiết kế chống spam cho API Chatbot và form đặt câu hỏi).
"""
from typing import Tuple
from django.core.cache import cache


def _client_identifier(request) -> str:
    """Định danh client theo user_id (nếu đã đăng nhập) hoặc IP."""
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        return f"user:{user.id}"
    xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
    ip = xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR', 'unknown')
    return f"ip:{ip}"


def check_rate_limit(request, scope: str, limit: int, window_seconds: int = 60) -> Tuple[bool, int]:
    """
    Kiểm tra và tăng bộ đếm request trong cửa sổ `window_seconds`.
    Trả về (is_limited, current_count).
    """
    ident = _client_identifier(request)
    cache_key = f"rl:{scope}:{ident}"
    current = cache.get(cache_key)
    if current is None:
        cache.set(cache_key, 1, timeout=window_seconds)
        return False, 1

    try:
        new_count = cache.incr(cache_key)
    except ValueError:
        new_count = int(current) + 1
        cache.set(cache_key, new_count, timeout=window_seconds)

    return new_count > limit, new_count
