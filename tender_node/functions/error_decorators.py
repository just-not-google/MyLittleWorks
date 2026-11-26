from tender_node.data.constants import NUMBER_ATTEMPTS
import time


def error_wrapping_and_none_output():
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                return result
            except Exception:
                return None
        return wrapper
    return decorator

def possibility_multiple_attempts(
        attempts: int = NUMBER_ATTEMPTS,
        is_stop: bool = True
):
    if attempts < 0:
        attempts = NUMBER_ATTEMPTS

    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(attempts):
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception:
                    if is_stop:
                        time.sleep(2)

                    continue
            return None
        return wrapper
    return decorator