"""
配置存储
Config Storage

处理配置的持久化存储
"""

import json
import base64
from pathlib import Path
from typing import Dict, Any, Optional
try:
    from cryptography.fernet import Fernet
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False
    Fernet = None

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ConfigStorage:
    """配置存储"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        初始化配置存储
        
        Args:
            config_dir: 配置目录（None 表示使用默认目录）
        """
        if config_dir is None:
            config_dir = Path.home() / ".scivis"
        
        self._config_dir = Path(config_dir)
        self._config_dir.mkdir(parents=True, exist_ok=True)
        
        # 密钥文件
        self._key_file = self._config_dir / ".key"
        self._cipher_suite: Optional[Fernet] = None
        self._init_encryption()
    
    def _init_encryption(self) -> None:
        """初始化加密"""
        if not CRYPTOGRAPHY_AVAILABLE:
            logger.warning("cryptography 库未安装，将使用明文存储")
            self._cipher_suite = None
            return
        
        try:
            if self._key_file.exists():
                # 加载密钥
                with open(self._key_file, 'rb') as f:
                    key = f.read()
            else:
                # 生成新密钥
                key = Fernet.generate_key()
                with open(self._key_file, 'wb') as f:
                    f.write(key)
                # 设置只有所有者可读
                self._key_file.chmod(0o600)
            
            self._cipher_suite = Fernet(key)
        except Exception as e:
            logger.warning(f"初始化加密失败，将使用明文存储: {e}")
            self._cipher_suite = None
    
    def save_json(
        self,
        filename: str,
        config_dict: Dict[str, Any],
        encrypt: bool = False
    ) -> bool:
        """
        保存 JSON 配置
        
        Args:
            config_dict: 配置字典
            filename: 文件名
            encrypt: 是否加密
            
        Returns:
            是否成功
        """
        try:
            file_path = self._config_dir / filename
            
            # 转换为 JSON
            json_str = json.dumps(config_dict, indent=2, ensure_ascii=False)
            
            if encrypt and self._cipher_suite:
                # 加密
                encrypted = self._cipher_suite.encrypt(json_str.encode('utf-8'))
                with open(file_path, 'wb') as f:
                    f.write(encrypted)
            else:
                # 明文保存
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(json_str)
            
            logger.debug(f"配置已保存: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存配置失败 {filename}: {e}")
            return False
    
    def load_json(
        self,
        filename: str,
        default: Optional[Dict[str, Any]] = None,
        encrypted: bool = False
    ) -> Dict[str, Any]:
        """
        加载 JSON 配置
        
        Args:
            filename: 文件名
            encrypted: 是否加密
            default: 默认配置
            
        Returns:
            配置字典
        """
        file_path = self._config_dir / filename
        
        if not file_path.exists():
            return default or {}
        
        try:
            if encrypted and self._cipher_suite:
                # 解密
                with open(file_path, 'rb') as f:
                    encrypted_data = f.read()
                decrypted = self._cipher_suite.decrypt(encrypted_data)
                json_str = decrypted.decode('utf-8')
            else:
                # 明文加载
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_str = f.read()
            
            config_dict = json.loads(json_str)
            logger.debug(f"配置已加载: {file_path}")
            return config_dict
            
        except json.JSONDecodeError as e:
            logger.error(f"配置 JSON 格式错误 {filename}: {e}")
            # 尝试修复
            return self._fix_json(file_path, default)
        except Exception as e:
            logger.error(f"加载配置失败 {filename}: {e}")
            return default or {}
    
    def _fix_json(self, file_path: Path, default: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        修复 JSON 文件
        
        Args:
            file_path: 文件路径
            default: 默认配置
            
        Returns:
            修复后的配置字典
        """
        try:
            # 备份原文件
            backup_path = file_path.with_suffix('.json.bak')
            if file_path.exists():
                import shutil
                shutil.copy2(file_path, backup_path)
                logger.info(f"已备份损坏的配置文件: {backup_path}")
            
            # 返回默认配置
            return default or {}
        except Exception as e:
            logger.error(f"修复配置文件失败: {e}")
            return default or {}
    
    def backup_config(self, filename: str, backup_suffix: str = ".bak") -> bool:
        """
        备份配置
        
        Args:
            filename: 配置文件名
            backup_suffix: 备份后缀
            
        Returns:
            是否成功
        """
        file_path = self._config_dir / filename
        if not file_path.exists():
            return False
        
        try:
            backup_path = file_path.with_suffix(file_path.suffix + backup_suffix)
            import shutil
            shutil.copy2(file_path, backup_path)
            logger.info(f"配置已备份: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"备份配置失败: {e}")
            return False
    
    def restore_config(self, filename: str, backup_suffix: str = ".bak") -> bool:
        """
        恢复配置
        
        Args:
            filename: 配置文件名
            backup_suffix: 备份后缀
            
        Returns:
            是否成功
        """
        file_path = self._config_dir / filename
        backup_path = file_path.with_suffix(file_path.suffix + backup_suffix)
        
        if not backup_path.exists():
            return False
        
        try:
            import shutil
            shutil.copy2(backup_path, file_path)
            logger.info(f"配置已恢复: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"恢复配置失败: {e}")
            return False
    
    def get_config_dir(self) -> Path:
        """获取配置目录"""
        return self._config_dir
    
    def export_config(self, filename: str, export_path: Path) -> bool:
        """
        导出配置
        
        Args:
            filename: 配置文件名
            export_path: 导出路径
            
        Returns:
            是否成功
        """
        file_path = self._config_dir / filename
        if not file_path.exists():
            return False
        
        try:
            import shutil
            shutil.copy2(file_path, export_path)
            logger.info(f"配置已导出: {export_path}")
            return True
        except Exception as e:
            logger.error(f"导出配置失败: {e}")
            return False
    
    def import_config(self, import_path: Path, filename: str) -> bool:
        """
        导入配置
        
        Args:
            import_path: 导入路径
            filename: 目标文件名
            
        Returns:
            是否成功
        """
        if not import_path.exists():
            return False
        
        try:
            # 备份现有配置
            self.backup_config(filename)
            
            # 导入
            target_path = self._config_dir / filename
            import shutil
            shutil.copy2(import_path, target_path)
            logger.info(f"配置已导入: {target_path}")
            return True
        except Exception as e:
            logger.error(f"导入配置失败: {e}")
            return False

