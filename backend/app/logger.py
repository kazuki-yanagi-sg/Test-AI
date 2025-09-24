import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logger(name: str = "ai_chat", level: str = None) -> logging.Logger:
    """
    統一されたロガーの設定
    """
    if level is None:
        from app.config import config
        level = config.LOG_LEVEL
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # すでにハンドラーがある場合はスキップ
    if logger.handlers:
        return logger
    
    # コンソールハンドラー
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    # 詳細なフォーマット
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(detailed_formatter)
    
    # ファイルハンドラー（オプション）
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(
        log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log",
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

# グローバルロガー
logger = setup_logger()