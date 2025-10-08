"""
Logging configuration for structured JSON logs compatible with Grafana/Loki
"""
import os
import sys
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_obj = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'level': record.levelname,
            'logger_name': record.name,
            'event': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add extra fields if present
        if hasattr(record, 'request_id'):
            log_obj['request_id'] = record.request_id
            
        if hasattr(record, 'user_id'):
            log_obj['user_id'] = record.user_id
            
        if hasattr(record, 'method'):
            log_obj['method'] = record.method
            
        if hasattr(record, 'url'):
            log_obj['url'] = record.url
            
        if hasattr(record, 'status_code'):
            log_obj['status_code'] = record.status_code
            
        if hasattr(record, 'process_time_seconds'):
            log_obj['process_time_seconds'] = record.process_time_seconds
            
        if hasattr(record, 'operation'):
            log_obj['operation'] = record.operation
            
        if hasattr(record, 'job_id'):
            log_obj['job_id'] = record.job_id
            
        # Add exception info if present
        if record.exc_info:
            log_obj['exception'] = self.formatException(record.exc_info)
            
        return json.dumps(log_obj)


def setup_logging():
    """Configure logging for the application"""
    
    # Get log level from environment
    log_level = os.environ.get('LOG_LEVEL', 'INFO').upper()
    log_dir = os.environ.get('BACKEND_LOG_DIR', './log/backend')
    
    # Create log directory if it doesn't exist
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    # Create formatters
    json_formatter = JSONFormatter()
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers
    root_logger.handlers = []
    
    # Console handler (for development)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(log_level)
    root_logger.addHandler(console_handler)
    
    # File handler with JSON formatting (for Promtail/Loki)
    log_file = Path(log_dir) / 'app.log'
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(json_formatter)
    file_handler.setLevel(log_level)
    root_logger.addHandler(file_handler)
    
    # Configure specific loggers
    
    # Reduce noise from libraries
    logging.getLogger('uvicorn.access').setLevel(logging.WARNING)
    logging.getLogger('uvicorn.error').setLevel(logging.INFO)
    logging.getLogger('asyncpg').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(
        "Logging configured",
        extra={
            'log_level': log_level,
            'log_dir': log_dir,
            'log_file': str(log_file)
        }
    )
    
    return logger


class RequestLoggerMiddleware:
    """Middleware to log HTTP requests with structured data"""
    
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger('request')
    
    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return
            
        start_time = datetime.now()
        request_id = str(datetime.now().timestamp())
        
        # Capture response status
        status_code = None
        
        async def send_wrapper(message):
            nonlocal status_code
            if message['type'] == 'http.response.start':
                status_code = message.get('status', 0)
            await send(message)
        
        # Process request
        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            # Calculate process time
            process_time = (datetime.now() - start_time).total_seconds()
            
            # Log request
            self.logger.info(
                "Request completed",
                extra={
                    'request_id': request_id,
                    'method': scope.get('method', ''),
                    'url': scope.get('path', ''),
                    'status_code': status_code,
                    'process_time_seconds': process_time
                }
            )