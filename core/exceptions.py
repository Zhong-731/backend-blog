"""
自定义异常模块
用于统一处理业务异常
"""
from typing import Any, Optional

class BaseException(Exception):
  """基础异常类"""
  
  def __init__(self, message: str = "操作失败", code:int = 400,  data: Optional[Any] = None):
    self.message = message
    self.code = code
    self.data = data
    super().__init__(self.message)

  def to_dict(self) -> dict:
    """转换为字典格式"""
    return {
        "code": self.code,
        "message": self.message,
        "data": self.data
    }
  

# ---------- 认证相关异常 ----------
class AuthenticationError(BaseException):
    """认证失败异常"""
    
    def __init__(self, message: str = "手机号或密码错误", code: int = 401):
        super().__init__(message=message, code=code)

class AccountDisabledError(BaseException):
    """账户禁用异常"""
    
    def __init__(self, message: str = "账户已被禁用", code: int = 403):
        super().__init__(message=message, code=code)

class TokenExpiredError(BaseException):
    """Token 过期异常"""
    
    def __init__(self, message: str = "登录已过期，请重新登录", code: int = 401):
        super().__init__(message=message, code=code)


class TokenInvalidError(BaseException):
    """Token 无效异常"""
    
    def __init__(self, message: str = "无效的登录凭证", code: int = 401):
        super().__init__(message=message, code=code)


# ---------- 用户相关异常 ----------
class UserNotFoundError(BaseException):
    """用户不存在异常"""
    
    def __init__(self, message: str = "用户不存在", code: int = 404):
        super().__init__(message=message, code=code)


class UserAlreadyExistsError(BaseException):
    """用户已存在异常"""
    
    def __init__(self, message: str = "该手机号已注册", code: int = 409):
        super().__init__(message=message, code=code)

# ---------- 角色相关异常 ----------
class RoleAlreadyExistsError(BaseException):
    "角色已存在异常"

    def __init__(self, message: str = "角色代码已存在", code: int = 409):
        super().__init__(message=message, code=code)

class RoleNotFoundError(BaseException):
    "角色不存在异常"

    def __init__(self, message: str = "角色不存在", code: int = 404):
        super().__init__(message, code)

class RoleInUseError(BaseException):
    "角色被引用不可删除异常"
    def __init__(self, message="角色已被用户引用，无法删除", code: int = 400):
        super().__init__(message, code)


# ---------- 权限相关异常 ----------
class PermissionAlreadyExistsError(BaseException):
    "权限编码已存在异常"
    def __init__(self, message="权限编码已存在", code: int = 409):
        super().__init__(message, code)

class PermissionNotFoundError(BaseException):
    "权限不存在异常"
    def __init__(self, message="权限不存在", code: int = 404):
        super().__init__(message, code)

class PermissionInUseError(BaseException):
    "权限被引用不可删除异常"
    def __init__(self, message="权限已被角色引用，无法删除", code: int = 400):
        super().__init__(message, code)


# ---------- 业务相关异常 ----------
class ValidationError(BaseException):
    """参数验证异常"""
    
    def __init__(self, message: str = "参数验证失败", code: int = 422, data: Optional[Any] = None):
        super().__init__(message=message, code=code, data=data)


class NotFoundError(BaseException):
    """资源不存在异常"""
    
    def __init__(self, message: str = "资源不存在", code: int = 404):
        super().__init__(message=message, code=code)


class PermissionDeniedError(BaseException):
    """权限不足异常"""
    
    def __init__(self, message: str = "权限不足", code: int = 403):
        super().__init__(message=message, code=code)


class ServerError(BaseException):
    """服务器内部异常"""
    
    def __init__(self, message: str = "服务器内部错误", code: int = 500):
        super().__init__(message=message, code=code)
