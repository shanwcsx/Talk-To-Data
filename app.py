import sys
import configparser

from dotenv import load_dotenv
load_dotenv()

from functools import wraps
from flask import Flask, jsonify, Response, request, redirect, url_for
import flask
import os
from cache import MemoryCache
import mysql.connector
import pysqlite3
import json

# 读取配置文件
config_parser = configparser.ConfigParser()
config_parser.read('talktodata.conf', encoding='utf-8')

# 向量数据库配置
vector_db_base_path = config_parser.get('VectorDB_dev', 'base_path') if sys.platform.startswith('win32') else config_parser.get('VectorDB', 'base_path')

# app = Flask(__name__, static_url_path='')
app = Flask(__name__, static_url_path='', static_folder='static-vue')

# SETUP
cache = MemoryCache()

from vanna.chromadb.chromadb_vector import ChromaDB_VectorStore
from vanna.qianwen.QianwenAI_chat import QianWenAI_Chat

class MyVanna(ChromaDB_VectorStore, QianWenAI_Chat):
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        QianWenAI_Chat.__init__(self, config=config)

# 数据源管理器类 - 管理多个数据源的Vanna实例
class DataSourceManager:
    def __init__(self):
        self.data_sources = {}  # {data_source_id: {'vn': vanna_instance, 'data_source': db_info}}
        self.current_data_source_id = None
        self._llm_config = None  # LLM配置（所有数据源共用）
    
    def _get_llm_config(self):
        """获取LLM配置"""
        if self._llm_config is None:
            if sys.platform.startswith("linux"):
                self._llm_config = {
                    "api_key": config_parser.get('LLM_server', 'api_key'),
                    "model": config_parser.get('LLM_server', 'model'),
                    "options": config_parser.get('LLM_server', 'options'),
                }
            else:
                self._llm_config = {
                    "api_key": config_parser.get('LLM_server_dev', 'api_key'),
                    "model": config_parser.get('LLM_server_dev', 'model'),
                    "options": config_parser.get('LLM_server_dev', 'options'),
                }
        return self._llm_config
    
    def get_data_source_info(self, data_source_id):
        """从数据库获取数据源信息"""
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (data_source_id,))
        data_source = cursor.fetchone()
        cursor.close()
        conn.close()
        return data_source
    
    def get_vanna_instance(self, data_source_id):
        """获取指定数据源的Vanna实例，如果不存在则创建"""
        if data_source_id is None:
            conn = mysql.connector.connect(**mysql_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM data_sources WHERE is_default = TRUE LIMIT 1")
            default_source = cursor.fetchone()
            cursor.close()
            conn.close()
            if default_source:
                data_source_id = default_source['id']
            else:
                raise Exception("没有默认数据源，请先添加数据源")
        
        if data_source_id not in self.data_sources:
            self._create_vanna_instance(data_source_id)
        
        return self.data_sources[data_source_id]['vn']
    
    def _create_vanna_instance(self, data_source_id):
        """为指定数据源创建Vanna实例（ChromaDB会在首次使用时自动创建）"""
        data_source = self.get_data_source_info(data_source_id)
        
        if not data_source:
            raise Exception(f"Data source {data_source_id} not found")
        
        llm_config = self._get_llm_config()
        vanna_config = {
            "path": data_source['vector_db_path'],
            "api_key": llm_config["api_key"],
            "model": llm_config["model"],
            "options": llm_config["options"],
            "initial_prompt": "Please answer me in Chinese.",
            "language": "Chinese"
        }
        
        vn = MyVanna(config=vanna_config)
        
        if data_source['type'] == 'mysql':
            vn.connect_to_mysql(
                host=data_source['mysql_host'],
                port=data_source['mysql_port'],
                dbname=data_source['mysql_database'],
                user=data_source['mysql_username'],
                password=data_source['mysql_password']
            )
        elif data_source['type'] == 'sqlite':
            vn.connect_to_sqlite(data_source['sqlite_path'])
        
        self.data_sources[data_source_id] = {
            'vn': vn,
            'data_source': data_source
        }
        print(f"Created Vanna instance for data source: {data_source['name']} (ID: {data_source_id})")
    
    def set_current(self, data_source_id):
        """设置当前数据源"""
        self.current_data_source_id = data_source_id
        if data_source_id not in self.data_sources:
            self._create_vanna_instance(data_source_id)
        print(f"Switched to data source ID: {data_source_id}")
    
    def get_current_vanna(self):
        """获取当前数据源的Vanna实例"""
        if self.current_data_source_id is None:
            conn = mysql.connector.connect(**mysql_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM data_sources WHERE is_default = TRUE LIMIT 1")
            default_source = cursor.fetchone()
            cursor.close()
            conn.close()
            if default_source:
                self.set_current(default_source['id'])
            else:
                raise Exception("没有默认数据源，请先添加数据源")
        return self.get_vanna_instance(self.current_data_source_id)
    
    def get_current_data_source_id(self):
        """获取当前数据源ID"""
        if self.current_data_source_id is None:
            conn = mysql.connector.connect(**mysql_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM data_sources WHERE is_default = TRUE LIMIT 1")
            default_source = cursor.fetchone()
            cursor.close()
            conn.close()
            if default_source:
                self.current_data_source_id = default_source['id']
        return self.current_data_source_id

# 全局数据源管理器
ds_manager = DataSourceManager()

if sys.platform.startswith("linux"):
    chromadb_path=r"/root/app_files/TalkToData/data/chroma_db"
    sqlite_path=r"/root/app_files/TalkToData/data/Chinook.sqlite"
    mysql_config = {
        "host": config_parser.get('mysql', 'host'),
        "port": config_parser.getint('mysql', 'port'),
        "user": config_parser.get('mysql', 'user'),
        "password": config_parser.get('mysql', 'password'),
        "database": config_parser.get('mysql', 'database')
    } 
    config = {
        "path": chromadb_path, #向量数据库存储路径
        "api_key": config_parser.get('LLM_server', 'api_key'),
        "model": config_parser.get('LLM_server', 'model'),  # 阿里云百炼平台模型
        "options": config_parser.get('LLM_server', 'options'),  # 控制生成随机性
        "initial_prompt": "Please answer me in Chinese.",
        "language": "Chinese"
    }
else:
    # chromadb_path=r'C:\Tiigee\git_repositories\TalkToData\Talk-To-Data\data\chroma_db' 
    # sqlite_path=r'C:\Tiigee\git_repositories\TalkToData\Talk-To-Data\data\Chinook.sqlite'
    chromadb_path=r'D:\shawn\Computer\git\Talk-To-Data\data\chroma_db' 
    sqlite_path=r'D:\shawn\Computer\git\Talk-To-Data\data\Chinook.sqlite'
    # 数据源管理 - 使用ECS MySQL数据库
    mysql_config = {
        "host": config_parser.get('mysql_dev', 'host'),
        "port": config_parser.getint('mysql_dev', 'port'),
        "user": config_parser.get('mysql_dev', 'user'),
        "password": config_parser.get('mysql_dev', 'password'),
        "database": config_parser.get('mysql_dev', 'database')
    }
    config = {
        "path": chromadb_path, #向量数据库存储路径
        "api_key": config_parser.get('LLM_server_dev', 'api_key'),
        "model": config_parser.get('LLM_server_dev', 'model'),  # 阿里云百炼平台模型
        "options": config_parser.get('LLM_server_dev', 'options'),  # 控制生成随机性
        "initial_prompt": "Please answer me in Chinese.",
        "language": "Chinese"
    } 

vn = MyVanna(config=config)
vn.connect_to_sqlite(sqlite_path)

# 初始化MySQL连接
def init_mysql_connection():
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        # 创建data_sources表（如果不存在）
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS data_sources (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            type ENUM('mysql', 'sqlite') NOT NULL,
            connection_string TEXT NOT NULL,
            mysql_host VARCHAR(255),
            mysql_port INT DEFAULT 3306,
            mysql_database VARCHAR(255),
            mysql_username VARCHAR(255),
            mysql_password VARCHAR(255),
            sqlite_path TEXT,
            vector_db_path VARCHAR(255),
            description TEXT,
            status VARCHAR(20) DEFAULT 'active',
            is_default BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        ''')
        
        # 不再自动添加默认SQLite数据库
        # 数据源需要用户手动添加
        
        cursor.close()
        conn.close()
        print("MySQL database initialized successfully")
    except Exception as e:
        print(f"Error initializing MySQL database: {e}")

# 初始化MySQL数据库
init_mysql_connection()

# 数据源管理API
@app.route('/api/v0/data_sources', methods=['GET'])
def get_data_sources():
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM data_sources")
        sources = cursor.fetchall()
        
        # 检查是否有默认数据源
        has_default = any(source.get('is_default') for source in sources)
        
        # 如果没有默认数据源，将第一个数据源设为默认
        if not has_default and sources:
            first_id = sources[0]['id']
            cursor.execute("UPDATE data_sources SET is_default = TRUE WHERE id = %s", (first_id,))
            conn.commit()
            
            # 重新获取更新后的数据源列表
            cursor.execute("SELECT * FROM data_sources")
            sources = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "data_sources", "data": sources})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources', methods=['POST'])
def add_data_source():
    data = request.json
    
    # 验证必填字段
    required_fields = ['name', 'type']
    for field in required_fields:
        if field not in data:
            return jsonify({"type": "error", "error": f"Missing required field: {field}"})
    
    # 构建连接字符串
    if data['type'] == 'mysql':
        connection_string = f"mysql://{data.get('mysql_username', '')}:{data.get('mysql_password', '')}@{data.get('mysql_host', '')}:{data.get('mysql_port', 3306)}/{data.get('mysql_database', '')}"
    elif data['type'] == 'sqlite':
        import os
        sqlite_path = data.get('sqlite_path', '')
        if not os.path.exists(sqlite_path):
            return jsonify({"type": "error", "error": f"SQLite database file does not exist: {sqlite_path}"})
        connection_string = f"sqlite:///{sqlite_path}"
    
    # 自动创建向量数据库目录
    import os
    import shutil
    import hashlib
    
    # 生成唯一的目录名称（基于数据源名称和当前时间）
    import time
    unique_id = hashlib.md5(f"{data['name']}_{time.time()}".encode()).hexdigest()[:8]
    vector_db_dir = os.path.join(vector_db_base_path, f"vectordb_{unique_id}")
    
    # 确保基础目录存在
    if not os.path.exists(vector_db_base_path):
        os.makedirs(vector_db_base_path)
    
    # 创建向量数据库子目录
    if os.path.exists(vector_db_dir):
        shutil.rmtree(vector_db_dir)
    os.makedirs(vector_db_dir)

    # 初始化空的 chromadb 数据库
    # from vanna.chromadb.chromadb_vector import ChromaDB_VectorStore
    # temp_config = {"path": vector_db_dir}
    # temp_chroma = ChromaDB_VectorStore(config=temp_config)
    # temp_chroma.connect()
    
    # 设置 vector_db_path
    data['vector_db_path'] = vector_db_dir
    
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 如果设置为默认数据源，先将其他所有数据源设置为非默认
        is_default = data.get('is_default', False)
        if is_default:
            cursor.execute("UPDATE data_sources SET is_default = FALSE")
        
        # 插入新数据源
        cursor.execute('''
        INSERT INTO data_sources (name, type, connection_string, mysql_host, mysql_port, mysql_database, mysql_username, mysql_password, sqlite_path, vector_db_path, description, status, is_default)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            data['name'],
            data['type'],
            connection_string,
            data.get('mysql_host', None),
            data.get('mysql_port', 3306),
            data.get('mysql_database', None),
            data.get('mysql_username', None),
            data.get('mysql_password', None),
            data.get('sqlite_path', None),
            data.get('vector_db_path', None),
            data.get('description', ''),
            data.get('status', 'active'),
            1 if is_default else 0
        ))
        
        conn.commit()
        new_id = cursor.lastrowid
        
        # 获取新插入的数据源
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (new_id,))
        new_source = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "data": new_source})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:id>', methods=['PUT'])
def update_data_source(id):
    data = request.json
    
    # 构建连接字符串
    if data.get('type') == 'mysql':
        connection_string = f"mysql://{data.get('mysql_username', '')}:{data.get('mysql_password', '')}@{data.get('mysql_host', '')}:{data.get('mysql_port', 3306)}/{data.get('mysql_database', '')}"
    elif data.get('type') == 'sqlite':
        import os
        sqlite_path = data.get('sqlite_path', '')
        if not os.path.exists(sqlite_path):
            return jsonify({"type": "error", "error": f"SQLite database file does not exist: {sqlite_path}"})
        connection_string = f"sqlite:///{sqlite_path}"
    else:
        # 如果类型没有变化，保持原有连接字符串
        connection_string = None
    
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 检查数据源是否存在
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (id,))
        existing_source = cursor.fetchone()
        
        if not existing_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "Data source not found"})
        
        # 更新数据源
        update_fields = []
        update_values = []
        
        if 'name' in data:
            update_fields.append("name = %s")
            update_values.append(data['name'])
        if 'type' in data:
            update_fields.append("type = %s")
            update_values.append(data['type'])
        if connection_string:
            update_fields.append("connection_string = %s")
            update_values.append(connection_string)
        if 'mysql_host' in data:
            update_fields.append("mysql_host = %s")
            update_values.append(data['mysql_host'])
        if 'mysql_port' in data:
            update_fields.append("mysql_port = %s")
            update_values.append(data['mysql_port'])
        if 'mysql_database' in data:
            update_fields.append("mysql_database = %s")
            update_values.append(data['mysql_database'])
        if 'mysql_username' in data:
            update_fields.append("mysql_username = %s")
            update_values.append(data['mysql_username'])
        if 'mysql_password' in data:
            update_fields.append("mysql_password = %s")
            update_values.append(data['mysql_password'])
        if 'sqlite_path' in data:
            update_fields.append("sqlite_path = %s")
            update_values.append(data['sqlite_path'])
        if 'vector_db_path' in data:
            update_fields.append("vector_db_path = %s")
            update_values.append(data['vector_db_path'])
        if 'description' in data:
            update_fields.append("description = %s")
            update_values.append(data['description'])
        if 'status' in data:
            update_fields.append("status = %s")
            update_values.append(data['status'])
        if 'is_default' in data:
            # 如果设置为默认数据源，先将其他所有数据源设置为非默认
            if data['is_default']:
                cursor.execute("UPDATE data_sources SET is_default = FALSE WHERE id != %s", (id,))
            update_fields.append("is_default = %s")
            update_values.append(1 if data['is_default'] else 0)
        
        if update_fields:
            update_query = f"UPDATE data_sources SET {', '.join(update_fields)} WHERE id = %s"
            update_values.append(id)
            
            cursor.execute(update_query, update_values)
            conn.commit()
        
        # 获取更新后的数据源
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (id,))
        updated_source = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "data": updated_source})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:id>', methods=['DELETE'])
def delete_data_source(id):
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 检查数据源是否存在
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (id,))
        source = cursor.fetchone()
        
        if not source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "Data source not found"})
        
        # 不能删除默认数据源
        if source.get('is_default'):
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "Cannot delete default data source"})
        
        # 删除数据源
        cursor.execute("DELETE FROM data_sources WHERE id = %s", (id,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "message": "Data source deleted successfully"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:id>/model_diagram', methods=['PUT'])
def save_model_diagram(id):
    """保存数据源的模型图"""
    data = request.json
    
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 检查数据源是否存在
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (id,))
        existing_source = cursor.fetchone()
        
        if not existing_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "Data source not found"})
        
        # 更新模型图
        model_diagram = data.get('model_diagram', '')
        cursor.execute("UPDATE data_sources SET model_diagram = %s, updated_at = NOW() WHERE id = %s", 
                     (model_diagram, id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "message": "模型图保存成功"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/current_data_source', methods=['GET'])
def get_current_data_source():
    """获取当前选中的数据源"""
    try:
        data_source_id = ds_manager.get_current_data_source_id()
        if data_source_id:
            data_source = ds_manager.get_data_source_info(data_source_id)
            return jsonify({
                "type": "current_data_source",
                "data_source_id": data_source_id,
                "data_source": data_source
            })
        else:
            return jsonify({
                "type": "current_data_source",
                "data_source_id": None,
                "data_source": None
            })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/set_data_source/<int:id>', methods=['POST'])
def set_current_data_source(id):
    """切换当前数据源"""
    try:
        ds_manager.set_current(id)
        data_source = ds_manager.get_data_source_info(id)
        return jsonify({
            "type": "success",
            "message": f"已切换到数据源: {data_source['name']}",
            "data_source_id": id,
            "data_source": data_source
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/test', methods=['POST'])
def test_data_source():
    data = request.json
    
    try:
        if data['type'] == 'mysql':
            # 测试MySQL连接
            conn = mysql.connector.connect(
                host=data['mysql_host'],
                port=data['mysql_port'],
                user=data['mysql_username'],
                password=data['mysql_password'],
                database=data['mysql_database']
            )
            conn.close()
        elif data['type'] == 'sqlite':
            # 测试SQLite连接
            import os
            if not os.path.exists(data['sqlite_path']):
                raise Exception(f"SQLite database file does not exist: {data['sqlite_path']}")
            conn = pysqlite3.connect(data['sqlite_path'])
            conn.close()
        
        return jsonify({"type": "success", "message": "Connection successful"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/mysql/databases', methods=['POST'])
def get_mysql_databases():
    """获取MySQL服务器中的所有数据库"""
    data = request.json
    
    try:
        # 连接MySQL服务器（不指定数据库）
        conn = mysql.connector.connect(
            host=data['mysql_host'],
            port=data['mysql_port'],
            user=data['mysql_username'],
            password=data['mysql_password']
        )
        
        cursor = conn.cursor()
        # 查询所有数据库
        cursor.execute("SHOW DATABASES")
        databases = [row[0] for row in cursor.fetchall()]
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "databases": databases})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/sqlite/files', methods=['POST'])
def get_sqlite_files():
    """获取指定目录及其所有子目录下的所有SQLite文件"""
    data = request.json
    directory = data.get('directory', '')
    
    try:
        import os
        
        if not os.path.exists(directory):
            return jsonify({"type": "error", "error": f"Directory does not exist: {directory}"})
        
        # 递归查找所有SQLite文件（.sqlite和.db扩展名）
        sqlite_files = []
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith('.sqlite') or file.endswith('.db'):
                    sqlite_files.append(os.path.join(root, file))
        
        return jsonify({"type": "success", "files": sqlite_files})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/tables', methods=['GET'])
def get_data_source_tables(data_source_id):
    """获取数据源的库表列表"""
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 从 metadata_tables 表中获取指定数据源的库表
        cursor.execute("SELECT * FROM metadata_tables WHERE data_source_id = %s", (data_source_id,))
        tables = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "tables", "data": tables})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/tables/<int:table_id>/structure', methods=['GET'])
def get_table_structure(table_id):
    """获取库表的结构信息"""
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 获取表的基本信息
        cursor.execute("SELECT * FROM metadata_tables WHERE id = %s", (table_id,))
        table_info = cursor.fetchone()
        
        if not table_info:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "表不存在"})
        
        # 获取列信息
        cursor.execute("""
            SELECT 
                column_name,
                data_type,
                column_description,
                is_primary_key,
                is_foreign_key,
                foreign_table,
                foreign_column,
                is_nullable,
                created_at,
                updated_at
            FROM metadata_columns
            WHERE table_id = %s
            ORDER BY id
        """, (table_id,))
        columns = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # 格式化列信息
        formatted_columns = []
        for col in columns:
            formatted_columns.append({
                'name': col['column_name'],
                'type': col['data_type'],
                'description': col['column_description'] or '-',
                'key': 'PRI' if col['is_primary_key'] else ('FK' if col.get('is_foreign_key') else ''),
                'nullable': bool(col['is_nullable']),
                'default': None,  # 如果需要可以添加默认值字段
                'extra': '',
                'is_foreign_key': bool(col.get('is_foreign_key', False)),
                'foreign_table': col.get('foreign_table'),
                'foreign_column': col.get('foreign_column')
            })
        
        # 生成索引信息（从主键列生成）
        primary_keys = [col['column_name'] for col in columns if col['is_primary_key']]
        indexes = []
        if primary_keys:
            indexes.append({
                'name': 'PRIMARY',
                'columns': primary_keys,
                'type': 'BTREE'
            })
        
        return jsonify({
            "type": "table_structure",
            "data": {
                "table_info": table_info,
                "columns": formatted_columns,
                "indexes": indexes
            }
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/update_knowledge', methods=['POST'])
def update_knowledge_from_metadata(data_source_id):
    """从元数据更新知识库"""
    try:
        # 从 metadata_tables 表中获取该数据源的所有库表的 table_ddl
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT table_name, table_ddl FROM metadata_tables WHERE data_source_id = %s", (data_source_id,))
        tables = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        if not tables:
            return jsonify({"type": "error", "error": "No tables found for this data source"})
        
        # 获取该数据源的Vanna实例
        vn = ds_manager.get_vanna_instance(data_source_id)
        
        # 将所有表的 DDL 写入知识库
        for table in tables:
            if table.get('table_ddl'):
                vn.train(ddl=table['table_ddl'])
        
        return jsonify({"type": "success", "message": f"成功从 {len(tables)} 个表的元数据更新知识库"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/update_documentation', methods=['POST'])
def update_documentation_from_metadata(data_source_id):
    """从元数据生成表说明文档并更新知识库"""
    try:
        # 从 metadata_tables 和 metadata_columns 表中获取该数据源的所有库表和字段信息
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 获取所有表
        cursor.execute("SELECT id, table_name, table_description FROM metadata_tables WHERE data_source_id = %s", (data_source_id,))
        tables = cursor.fetchall()
        
        if not tables:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "No tables found for this data source"})
        
        # 先收集所有表的文档数据，关闭数据库连接
        table_docs = []
        for table in tables:
            table_id = table['id']
            table_name = table['table_name']
            table_description = table.get('table_description', '')
            
            # 获取该表的所有字段信息
            cursor.execute("""
                SELECT column_name, data_type, column_description, is_primary_key, is_foreign_key, foreign_table, foreign_column, is_nullable
                FROM metadata_columns WHERE table_id = %s
            """, (table_id,))
            columns = cursor.fetchall()
            
            # 生成表说明文档
            doc_lines = []
            doc_lines.append(f"## 表: {table_name}")
            if table_description:
                doc_lines.append(f"**表描述**: {table_description}")
            doc_lines.append("")
            
            if columns:
                doc_lines.append("### 字段列表:")
                for col in columns:
                    col_name = col['column_name']
                    col_type = col['data_type']
                    col_desc = col.get('column_description', '')
                    is_primary = bool(col.get('is_primary_key', 0))
                    is_foreign = bool(col.get('is_foreign_key', 0))
                    foreign_table = col.get('foreign_table')
                    foreign_column = col.get('foreign_column')
                    is_nullable = bool(col.get('is_nullable', 1))
                    
                    col_info = f"- **{col_name}** ({col_type})"
                    extra_info = []
                    if is_primary:
                        extra_info.append("主键")
                    if is_foreign and foreign_table and foreign_column:
                        extra_info.append(f"外键 → {foreign_table}.{foreign_column}")
                    if not is_nullable:
                        extra_info.append("非空")
                    
                    if extra_info:
                        col_info += f" [{', '.join(extra_info)}]"
                    
                    if col_desc:
                        col_info += f" - {col_desc}"
                    
                    doc_lines.append(col_info)
            
            table_documentation = "\n".join(doc_lines)
            if table_documentation:
                table_docs.append(table_documentation)
        
        # 关闭数据库连接
        cursor.close()
        conn.close()
        
        # 获取该数据源的Vanna实例
        vn = ds_manager.get_vanna_instance(data_source_id)
        
        # 将所有生成的文档写入知识库
        doc_count = 0
        for doc in table_docs:
            vn.train(documentation=doc)
            doc_count += 1
        
        return jsonify({"type": "success", "message": f"成功为 {doc_count} 个表生成说明文档并更新知识库"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/sample_questions', methods=['GET'])
def get_sample_questions(data_source_id):
    """获取数据源的示例问题列表"""
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 从 sample_questions 表中获取指定数据源的示例问题
        cursor.execute("SELECT * FROM sample_questions WHERE data_source_id = %s ORDER BY created_at DESC", (data_source_id,))
        questions = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({"type": "sample_questions", "data": questions})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/sample_questions', methods=['POST'])
def add_sample_question():
    """添加示例问题"""
    try:
        data = request.get_json()
        data_source_id = data.get('data_source_id')
        question = data.get('question')
        question_sql = data.get('question_sql', '')
        table_list = data.get('table_list')
        is_active = data.get('is_active', True)
        
        if not data_source_id or not question:
            return jsonify({"type": "error", "error": "缺少必要参数"})
        
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        # 插入示例问题
        cursor.execute("""
            INSERT INTO sample_questions (data_source_id, question, question_sql, table_list, is_active, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
        """, (data_source_id, question, question_sql, table_list, is_active))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "message": "示例问题添加成功"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/sample_questions/<int:question_id>', methods=['PUT'])
def update_sample_question(question_id):
    """更新示例问题"""
    try:
        data = request.get_json()
        question = data.get('question')
        question_sql = data.get('question_sql', '')
        table_list = data.get('table_list')
        is_active = data.get('is_active', True)
        
        if not question:
            return jsonify({"type": "error", "error": "问题内容不能为空"})
        
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE sample_questions 
            SET question = %s, question_sql = %s, table_list = %s, is_active = %s, updated_at = NOW()
            WHERE id = %s
        """, (question, question_sql, table_list, is_active, question_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "message": "示例问题更新成功"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/sample_questions/<int:question_id>', methods=['DELETE'])
def delete_sample_question(question_id):
    """删除示例问题"""
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM sample_questions WHERE id = %s", (question_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"type": "success", "message": "示例问题删除成功"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/generate_sample_questions', methods=['POST'])
def generate_sample_questions():
    """AI生成示例问题"""
    try:
        data = request.get_json()
        data_source_id = data.get('data_source_id')
        prompt = data.get('prompt', '')
        count = data.get('count', 10)
        
        if not data_source_id:
            return jsonify({"type": "error", "error": "缺少数据源ID"})
        
        # 限制问题数量
        count = min(max(1, count), 50)
        
        # 获取数据源信息
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 获取数据源信息
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (data_source_id,))
        data_source = cursor.fetchone()
        
        if not data_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "数据源不存在"})
        
        # 获取数据源的表信息
        cursor.execute("SELECT table_name FROM metadata_tables WHERE data_source_id = %s", (data_source_id,))
        tables = cursor.fetchall()
        table_names = [table['table_name'] for table in tables]
        
        cursor.close()
        conn.close()
        
        # 构建提示词
        base_prompt = f"请为以下数据库表生成{count}个有意义的数据分析问题：\n"
        base_prompt += "表名列表：\n"
        for table in table_names:
            base_prompt += f"- {table}\n"
        
        if prompt:
            base_prompt += f"\n额外要求：{prompt}\n"
        
        base_prompt += "\n请确保生成的问题：\n"
        base_prompt += "1. 与这些表的业务场景相关\n"
        base_prompt += "2. 覆盖不同类型的分析需求\n"
        base_prompt += "3. 问题表述清晰明确\n"
        base_prompt += "4. 每个问题占一行\n"
        
        # 获取Vanna实例
        vn = ds_manager.get_vanna_instance(data_source_id)
        
        # 调用LLM生成问题
        # 使用vn.submit_prompt()方法，这样不会尝试执行SQL
        response = vn.submit_prompt([vn.user_message(base_prompt)])
        
        # 解析生成的问题
        generated_questions = []
        if response:
            lines = response.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line:
                    # 移除行首的数字编号（如 "1. "）
                    import re
                    line = re.sub(r'^\d+\.\s*', '', line)
                    if line:
                        generated_questions.append(line)
        
        # 限制返回数量
        generated_questions = generated_questions[:count]
        
        return jsonify({"type": "success", "questions": generated_questions})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/refresh_metadata', methods=['POST'])
def refresh_metadata(data_source_id):
    """更新数据源的元数据"""
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 获取数据源信息
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (data_source_id,))
        data_source = cursor.fetchone()
        
        if not data_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "数据源不存在"})
        
        # 根据数据源类型连接数据库
        if data_source['type'] == 'mysql':
            # 连接 MySQL 数据库
            db_config = {
                'host': data_source['mysql_host'],
                'port': data_source['mysql_port'],
                'user': data_source['mysql_username'],
                'password': data_source['mysql_password'],
                'database': data_source['mysql_database']
            }
            db_conn = mysql.connector.connect(**db_config)
            db_cursor = db_conn.cursor(dictionary=True)
            
            # 获取所有表
            db_cursor.execute("SHOW TABLES")
            tables = [list(row.values())[0] for row in db_cursor.fetchall()]
            
            # 获取每个表的列信息
            for table_name in tables:
                # 获取表的 DDL
                db_cursor.execute(f"SHOW CREATE TABLE `{table_name}`")
                create_table_row = db_cursor.fetchone()
                table_ddl = list(create_table_row.values())[1] if create_table_row else ''
                
                # 检查表是否已存在于 metadata_tables 中
                cursor.execute("SELECT id FROM metadata_tables WHERE data_source_id = %s AND table_name = %s", 
                             (data_source_id, table_name))
                existing_table = cursor.fetchone()
                
                if existing_table:
                    table_id = existing_table['id']
                    # 更新表信息（包括 DDL）
                    cursor.execute("""
                        UPDATE metadata_tables 
                        SET table_name = %s, table_ddl = %s, updated_at = NOW()
                        WHERE id = %s
                    """, (table_name, table_ddl, table_id))
                    
                    # 删除旧的列信息
                    cursor.execute("DELETE FROM metadata_columns WHERE table_id = %s", (table_id,))
                else:
                    # 插入新表信息（包括 DDL）
                    cursor.execute("""
                        INSERT INTO metadata_tables (data_source_id, table_name, table_ddl, created_at, updated_at)
                        VALUES (%s, %s, %s, NOW(), NOW())
                    """, (data_source_id, table_name, table_ddl))
                    table_id = cursor.lastrowid
                
                # 获取列信息
                db_cursor.execute(f"SHOW FULL COLUMNS FROM `{table_name}`")
                columns = db_cursor.fetchall()
                
                # 获取外键信息
                db_cursor.execute(f"""
                    SELECT 
                        COLUMN_NAME,
                        REFERENCED_TABLE_NAME,
                        REFERENCED_COLUMN_NAME
                    FROM information_schema.KEY_COLUMN_USAGE
                    WHERE TABLE_SCHEMA = %s 
                    AND TABLE_NAME = %s 
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                """, (data_source['mysql_database'], table_name))
                foreign_keys = db_cursor.fetchall()
                
                # 构建外键映射字典
                foreign_key_map = {}
                for fk in foreign_keys:
                    foreign_key_map[fk['COLUMN_NAME']] = {
                        'table': fk['REFERENCED_TABLE_NAME'],
                        'column': fk['REFERENCED_COLUMN_NAME']
                    }
                
                # 插入列信息
                for col in columns:
                    is_primary = 'PRI' in col.get('Key', '')
                    is_nullable = col.get('Null', 'YES') == 'YES'
                    col_name = col['Field']
                    
                    # 检查是否为外键
                    is_foreign = col_name in foreign_key_map
                    foreign_table = foreign_key_map[col_name]['table'] if is_foreign else None
                    foreign_column = foreign_key_map[col_name]['column'] if is_foreign else None
                    
                    cursor.execute("""
                        INSERT INTO metadata_columns 
                        (table_id, column_name, data_type, column_description, is_primary_key, is_foreign_key, foreign_table, foreign_column, is_nullable, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, (
                        table_id,
                        col_name,
                        col['Type'],
                        col.get('Comment', ''),
                        1 if is_primary else 0,
                        1 if is_foreign else 0,
                        foreign_table,
                        foreign_column,
                        1 if is_nullable else 0
                    ))
            
            db_cursor.close()
            db_conn.close()
            
            # 提交事务
            conn.commit()
        elif data_source['type'] == 'sqlite':
            # import sqlite3
            
            # 连接 SQLite 数据库
            sqlite_path = data_source['sqlite_path']
            db_conn = pysqlite3.connect(sqlite_path)
            db_cursor = db_conn.cursor()
            
            # 获取所有表
            db_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in db_cursor.fetchall()]
            
            # 获取每个表的列信息
            for table_name in tables:
                # 获取表的 DDL
                db_cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
                ddl_row = db_cursor.fetchone()
                table_ddl = ddl_row[0] if ddl_row else ''
                
                # 检查表是否已存在于 metadata_tables 中
                cursor.execute("SELECT id FROM metadata_tables WHERE data_source_id = %s AND table_name = %s", 
                             (data_source_id, table_name))
                existing_table = cursor.fetchone()
                
                if existing_table:
                    table_id = existing_table['id']
                    # 更新表信息（包括 DDL）
                    cursor.execute("""
                        UPDATE metadata_tables 
                        SET table_name = %s, table_ddl = %s, updated_at = NOW()
                        WHERE id = %s
                    """, (table_name, table_ddl, table_id))
                    
                    # 删除旧的列信息
                    cursor.execute("DELETE FROM metadata_columns WHERE table_id = %s", (table_id,))
                else:
                    # 插入新表信息（包括 DDL）
                    cursor.execute("""
                        INSERT INTO metadata_tables (data_source_id, table_name, table_ddl, created_at, updated_at)
                        VALUES (%s, %s, %s, NOW(), NOW())
                    """, (data_source_id, table_name, table_ddl))
                    table_id = cursor.lastrowid
                
                # 获取列信息
                db_cursor.execute(f"PRAGMA table_info({table_name})")
                columns = db_cursor.fetchall()
                
                # 获取外键信息
                db_cursor.execute(f"PRAGMA foreign_key_list({table_name})")
                foreign_keys = db_cursor.fetchall()
                
                # 构建外键映射字典
                foreign_key_map = {}
                for fk in foreign_keys:
                    # fk: (id, seq, table, from, to, on_update, on_delete, match)
                    from_col = fk[3]
                    to_table = fk[2]
                    to_col = fk[4]
                    foreign_key_map[from_col] = {
                        'table': to_table,
                        'column': to_col
                    }
                
                # 插入列信息
                for col in columns:
                    # col: (cid, name, type, notnull, dflt_value, pk)
                    cid, col_name, col_type, notnull, dflt_value, pk = col
                    is_primary = pk == 1
                    is_nullable = notnull == 0
                    
                    # 检查是否为外键
                    is_foreign = col_name in foreign_key_map
                    foreign_table = foreign_key_map[col_name]['table'] if is_foreign else None
                    foreign_column = foreign_key_map[col_name]['column'] if is_foreign else None
                    
                    cursor.execute("""
                        INSERT INTO metadata_columns 
                        (table_id, column_name, data_type, column_description, is_primary_key, is_foreign_key, foreign_table, foreign_column, is_nullable, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """, (
                        table_id,
                        col_name,
                        col_type,
                        '',  # SQLite 没有注释字段
                        1 if is_primary else 0,
                        1 if is_foreign else 0,
                        foreign_table,
                        foreign_column,
                        1 if is_nullable else 0
                    ))
            
            db_cursor.close()
            db_conn.close()
            
            # 提交事务
            conn.commit()
        else:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "不支持的数据源类型"})
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "type": "success",
            "message": f"已更新 {len(tables)} 个表的元数据"
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/generate_metadata_descriptions', methods=['POST'])
def generate_metadata_descriptions(data_source_id):
    """AI生成元数据描述（表描述和字段描述）"""
    try:
        request_data = request.get_json() or {}
        user_prompt = request_data.get('prompt', '')
        
        # 获取数据源信息
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (data_source_id,))
        data_source = cursor.fetchone()
        
        if not data_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "数据源不存在"})
        
        # 获取该数据源的所有表及其字段
        cursor.execute("""
            SELECT mt.id as table_id, mt.table_name, mt.table_description, mc.column_name, mc.data_type, mc.column_description, mc.is_primary_key, mc.is_foreign_key
            FROM metadata_tables mt
            LEFT JOIN metadata_columns mc ON mt.id = mc.table_id
            WHERE mt.data_source_id = %s
            ORDER BY mt.table_name, mc.column_name
        """, (data_source_id,))
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if not rows:
            return jsonify({"type": "error", "error": "该数据源没有元数据，请先刷新元数据"})
        
        # 按表分组
        tables_info = {}
        for row in rows:
            table_name = row['table_name']
            if table_name not in tables_info:
                tables_info[table_name] = {
                    'table_id': row['table_id'],
                    'table_name': table_name,
                    'table_description': row['table_description'] or '',
                    'columns': []
                }
            if row['column_name']:
                tables_info[table_name]['columns'].append({
                    'column_name': row['column_name'],
                    'data_type': row['data_type'],
                    'column_description': row['column_description'] or '',
                    'is_primary_key': bool(row['is_primary_key']),
                    'is_foreign_key': bool(row['is_foreign_key'])
                })
        
        # 构建提示词
        tables_list = list(tables_info.values())
        schema_description = "数据源包含以下表及其字段：\n\n"
        for table in tables_list:
            schema_description += f"表名: {table['table_name']}\n"
            schema_description += f"现有描述: {table['table_description'] if table['table_description'] else '暂无'}\n"
            schema_description += "字段:\n"
            for col in table['columns']:
                pk_marker = " [主键]" if col['is_primary_key'] else ""
                fk_marker = " [外键]" if col['is_foreign_key'] else ""
                schema_description += f"  - {col['column_name']} ({col['data_type']}){pk_marker}{fk_marker} - 现有描述: {col['column_description'] if col['column_description'] else '暂无'}\n"
            schema_description += "\n"
        
        system_prompt = """你是一个数据库专家，负责为数据库表和字段生成准确、简洁的中文描述。

请根据表名、字段名、数据类型等信息，生成表描述和字段描述。

要求：
1. 表描述应该说明表的用途和包含的主要数据
2. 字段描述应该简洁明了，说明字段的含义
3. 如果表或字段已有描述，可以基于已有信息优化或保留
4. 描述应该专业、准确、简洁
5. 只需要输出JSON格式的结果，不要输出其他内容

输出格式：
{
    "tables": [
        {
            "table_name": "表名",
            "table_description": "表描述",
            "columns": [
                {
                    "column_name": "字段名",
                    "column_description": "字段描述"
                }
            ]
        }
    ]
}"""
        
        user_message = f"请为以下数据源生成表和字段描述：\n\n{schema_description}"
        if user_prompt:
            user_message += f"\n\n用户补充说明：{user_prompt}"
        
        # 调用LLM
        from openai import OpenAI
        
        llm_api_key = config_parser.get('LLM_server_dev', 'api_key') if sys.platform.startswith('win32') else config_parser.get('LLM_server', 'api_key')
        llm_model = config_parser.get('LLM_server_dev', 'model') if sys.platform.startswith('win32') else config_parser.get('LLM_server', 'model')
        
        client = OpenAI(
            api_key=llm_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
        
        response = client.chat.completions.create(
            model=llm_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # 尝试解析JSON
        import re
        json_match = re.search(r'\{[\s\S]*\}', result_text)
        if json_match:
            result_json = json.loads(json_match.group())
        else:
            return jsonify({"type": "error", "error": "LLM返回格式错误，无法解析"})
        
        return jsonify({
            "type": "generated_descriptions",
            "data": {
                "tables": result_json.get('tables', []),
                "raw_response": result_text
            }
        })
        
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/data_sources/<int:data_source_id>/save_metadata_descriptions', methods=['POST'])
def save_metadata_descriptions(data_source_id):
    """保存AI生成的元数据描述"""
    try:
        request_data = request.get_json()
        tables_descriptions = request_data.get('tables', [])
        
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # 获取数据源信息
        cursor.execute("SELECT * FROM data_sources WHERE id = %s", (data_source_id,))
        data_source = cursor.fetchone()
        
        if not data_source:
            cursor.close()
            conn.close()
            return jsonify({"type": "error", "error": "数据源不存在"})
        
        updated_tables = 0
        updated_columns = 0
        
        for table_info in tables_descriptions:
            table_name = table_info.get('table_name')
            table_description = table_info.get('table_description', '')
            columns = table_info.get('columns', [])
            
            # 更新表描述
            cursor.execute("""
                UPDATE metadata_tables 
                SET table_description = %s, updated_at = NOW()
                WHERE data_source_id = %s AND table_name = %s
            """, (table_description, data_source_id, table_name))
            
            if cursor.rowcount > 0:
                updated_tables += 1
            
            # 更新字段描述
            for col_info in columns:
                column_name = col_info.get('column_name')
                column_description = col_info.get('column_description', '')
                
                cursor.execute("""
                    UPDATE metadata_columns mc
                    JOIN metadata_tables mt ON mc.table_id = mt.id
                    SET mc.column_description = %s, mc.updated_at = NOW()
                    WHERE mt.data_source_id = %s AND mt.table_name = %s AND mc.column_name = %s
                """, (column_description, data_source_id, table_name, column_name))
                
                if cursor.rowcount > 0:
                    updated_columns += 1
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "type": "success",
            "message": f"已更新 {updated_tables} 个表和 {updated_columns} 个字段的描述"
        })
        
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

######################################################################################

# NO NEED TO CHANGE ANYTHING BELOW THIS LINE
def requires_cache(fields):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            id = request.args.get('id')

            if id is None:
                return jsonify({"type": "error", "error": "No id provided"})
            
            for field in fields:
                if cache.get(id=id, field=field) is None:
                    return jsonify({"type": "error", "error": f"No {field} found"})
            
            field_values = {field: cache.get(id=id, field=field) for field in fields}
            
            # Add the id to the field_values
            field_values['id'] = id
            
            # Always get data_source_id from cache if available
            data_source_id = cache.get(id=id, field='data_source_id')
            if data_source_id is not None:
                field_values['data_source_id'] = data_source_id

            return f(*args, **field_values, **kwargs)
        return decorated
    return decorator

@app.route('/api/v0/generate_questions', methods=['GET'])
def generate_questions():
    return jsonify({
        "type": "question_list", 
        "questions": vn.generate_questions(),
        "header": "Here are some questions you can ask:"
        })

@app.route('/api/v0/generate_sql', methods=['GET'])
def generate_sql():
    question = flask.request.args.get('question')
    data_source_id = flask.request.args.get('data_source_id', type=int)

    if question is None:
        return jsonify({"type": "error", "error": "No question provided"})

    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

    id = cache.generate_id(question=question)
    # sql = vn.generate_sql(question=question, allow_llm_to_see_data=True)
    sql = vn.generate_sql(question=question)

    import datetime
    timestamp = datetime.datetime.now().isoformat()

    cache.set(id=id, field='question', value=question)
    cache.set(id=id, field='sql', value=sql)
    cache.set(id=id, field='data_source_id', value=data_source_id)
    cache.set(id=id, field='timestamp', value=timestamp)

    return jsonify(
        {
            "type": "sql", 
            "id": id,
            "text": sql,
            "data_source_id": data_source_id,
        })

@app.route('/api/v0/run_sql', methods=['GET'])
@requires_cache(['sql'])
def run_sql(id: str, sql: str, data_source_id=None):
    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        df = vn.run_sql(sql=sql)

        cache.set(id=id, field='df', value=df)

        return jsonify(
            {
                "type": "df", 
                "id": id,
                "df": df.head(10).to_json(orient='records'),
            })

    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/download_csv', methods=['GET'])
@requires_cache(['df'])
def download_csv(id: str, df):
    csv = df.to_csv()

    return Response(
        csv,
        mimetype="text/csv",
        headers={"Content-disposition":
                 f"attachment; filename={id}.csv"})

@app.route('/api/v0/generate_plotly_figure', methods=['GET'])
@requires_cache(['df', 'question', 'sql'])
def generate_plotly_figure(id: str, df, question, sql, data_source_id=None):
    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        code = vn.generate_plotly_code(question=question, sql=sql, df_metadata=f"Running df.dtypes gives:\n {df.dtypes}")
        fig = vn.get_plotly_figure(plotly_code=code, df=df, dark_mode=False)
        fig_json = fig.to_json()

        cache.set(id=id, field='fig_json', value=fig_json)

        return jsonify(
            {
                "type": "plotly_figure", 
                "id": id,
                "fig": fig_json,
            })
    except Exception as e:
        import traceback
        traceback.print_exc()

        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/get_training_data', methods=['GET'])
def get_training_data():
    data_source_id = request.args.get('data_source_id', type=int)
    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        df = vn.get_training_data()
        return jsonify({
            "type": "df", 
            "id": "training_data",
            "df": df.to_json(orient='records'),
            "data_source_id": data_source_id,
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/remove_training_data', methods=['POST'])
def remove_training_data():
    id = flask.request.json.get('id')
    data_source_id = flask.request.json.get('data_source_id')

    if id is None:
        return jsonify({"type": "error", "error": "No id provided"})

    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        if vn.remove_training_data(id=id):
            return jsonify({"success": True})
        else:
            return jsonify({"type": "error", "error": "Couldn't remove training data"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/train', methods=['POST'])
def add_training_data():
    question = flask.request.json.get('question')
    sql = flask.request.json.get('sql')
    ddl = flask.request.json.get('ddl')
    documentation = flask.request.json.get('documentation')
    data_source_id = flask.request.json.get('data_source_id')

    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        id = vn.train(question=question, sql=sql, ddl=ddl, documentation=documentation)
        return jsonify({"id": id, "data_source_id": data_source_id})
    except Exception as e:
        print("TRAINING ERROR", e)
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/generate_followup_questions', methods=['GET'])
@requires_cache(['df', 'question', 'sql'])
def generate_followup_questions(id: str, df, question, sql, data_source_id=None):
    try:
        vn = ds_manager.get_vanna_instance(data_source_id)
        followup_questions = vn.generate_followup_questions(question=question, sql=sql, df=df)

        cache.set(id=id, field='followup_questions', value=followup_questions)

        return jsonify(
            {
                "type": "question_list", 
                "id": id,
                "questions": followup_questions,
                "header": "Here are some followup questions you can ask:"
            })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/load_question', methods=['GET'])
@requires_cache(['question', 'sql', 'df', 'fig_json', 'followup_questions'])
def load_question(id: str, question, sql, df, fig_json, followup_questions, data_source_id=None):
    try:
        return jsonify(
            {
                "type": "question_cache", 
                "id": id,
                "question": question,
                "sql": sql,
                "df": df.head(10).to_json(orient='records'),
                "fig": fig_json,
                "followup_questions": followup_questions,
            })

    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/question_history', methods=['GET'])
def get_question_history():
    data_source_id = flask.request.args.get('data_source_id', type=int)
    questions = cache.get_all(field_list=['question', 'timestamp'], data_source_id=data_source_id)
    # 按时间戳排序
    questions.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return jsonify({"type": "question_history", "questions": questions})

@app.route('/')
def root():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    # app.run(debug=True)
    app.run(debug=False)