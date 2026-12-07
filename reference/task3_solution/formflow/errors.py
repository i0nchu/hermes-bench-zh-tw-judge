class FormflowError(Exception):
    """formflow 所有自訂例外的基底類別。"""


class TransientError(FormflowError):
    """暫時性錯誤（例如資料庫被鎖定、I/O 逾時），稍後重試可能成功。"""


class ValidationError(FormflowError, ValueError):
    """資料內容錯誤（格式不符、缺欄位、金額不合法），重試也不會成功。"""
