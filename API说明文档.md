# API说明文档

## 1. 文档简介

本文档描述了基于AI的自然语言数据分析系统的后端API接口，包括数据源管理、自然语言处理、知识库管理和历史记录管理等功能。这些接口用于前端与后端之间的通信，实现用户通过自然语言查询数据库、获取分析结果和可视化图表的功能。

## 2. API基础URL

所有API接口的基础URL为：`http://服务器地址:5000/api/v0`

## 3. 认证方式

本系统目前未实现用户认证机制，所有API接口均可直接访问。

## 4. 错误处理

API接口返回的错误格式统一为：

```json
{
  "type": "error",
  "error": "错误信息"
}
```

## 5. API接口列表

### 5.1 数据源管理接口

| API路径 | 方法 | 功能描述 |
|---------|------|----------|
| `/data_sources` | GET | 获取数据源列表 |
| `/data_sources` | POST | 添加数据源 |
| `/data_sources/<id>` | PUT | 更新数据源 |
| `/data_sources/<id>` | DELETE | 删除数据源 |
| `/data_sources/test` | POST | 测试数据源连接 |
| `/data_sources/<data_source_id>/tables` | GET | 获取数据源的库表列表 |
| `/data_sources/tables/<table_id>/structure` | GET | 获取库表的结构信息 |
| `/data_sources/<data_source_id>/refresh_metadata` | POST | 更新数据源的元数据 |

### 5.2 自然语言处理接口

| API路径 | 方法 | 功能描述 |
|---------|------|----------|
| `/generate_questions` | GET | 生成示例问题 |
| `/generate_sql` | GET | 自然语言转SQL |
| `/run_sql` | GET | 执行SQL查询 |
| `/download_csv` | GET | 下载CSV数据 |
| `/generate_plotly_figure` | GET | 生成可视化图表 |
| `/generate_followup_questions` | GET | 生成跟进问题 |
| `/load_question` | GET | 加载历史问题 |
| `/get_question_history` | GET | 获取问题历史 |

### 5.3 知识库管理接口

| API路径 | 方法 | 功能描述 |
|---------|------|----------|
| `/get_training_data` | GET | 获取训练数据 |
| `/remove_training_data` | POST | 删除训练数据 |
| `/train` | POST | 添加训练数据 |

## 6. 接口详细说明

### 6.1 数据源管理接口

#### 6.1.1 获取数据源列表

**路径**: `/data_sources`
**方法**: GET
**功能**: 获取所有数据源的列表
**接口功能说明**: 该接口用于获取系统中所有已配置的数据源信息，包括默认数据源和用户添加的数据源。接口会自动检查是否存在默认数据源，如果没有则将第一个数据源设为默认。返回的数据源信息包含名称、类型、连接字符串、状态等详细信息，前端可以根据这些信息展示数据源列表并允许用户选择使用哪个数据源。

**返回格式**:

```json
{
  "type": "data_sources",
  "data": [
    {
      "id": 1,
      "name": "默认SQLite数据库",
      "type": "sqlite",
      "connection_string": "sqlite:///path/to/Chinook.sqlite",
      "sqlite_path": "/path/to/Chinook.sqlite",
      "vector_db_path": "/path/to/chroma_db",
      "description": "默认的Chinook示例数据库",
      "status": "active",
      "is_default": true,
      "created_at": "2023-01-01 00:00:00",
      "updated_at": "2023-01-01 00:00:00"
    }
  ]
}
```

#### 6.1.2 添加数据源

**路径**: `/data_sources`
**方法**: POST
**功能**: 添加新的数据源
**接口功能说明**: 该接口用于添加新的数据源，支持MySQL和SQLite两种类型。接口会自动构建连接字符串，并为新数据源创建对应的向量数据库目录。如果设置了默认数据源，会先将其他所有数据源设置为非默认。添加成功后返回新数据源的完整信息，包括自动生成的ID和向量数据库路径。

**请求体**:

```json
{
  "name": "新数据源",
  "type": "mysql", // 或 "sqlite"
  "mysql_host": "localhost",
  "mysql_port": 3306,
  "mysql_database": "test_db",
  "mysql_username": "root",
  "mysql_password": "password",
  "description": "测试数据源",
  "status": "active",
  "is_default": false
}
```

**返回格式**:

```json
{
  "type": "success",
  "data": {
    "id": 2,
    "name": "新数据源",
    "type": "mysql",
    "connection_string": "mysql://root:password@localhost:3306/test_db",
    "mysql_host": "localhost",
    "mysql_port": 3306,
    "mysql_database": "test_db",
    "mysql_username": "root",
    "mysql_password": "password",
    "vector_db_path": "/path/to/vectordb_12345678",
    "description": "测试数据源",
    "status": "active",
    "is_default": false,
    "created_at": "2023-01-01 00:00:00",
    "updated_at": "2023-01-01 00:00:00"
  }
}
```

#### 6.1.3 更新数据源

**路径**: `/data_sources/<id>`
**方法**: PUT
**功能**: 更新指定ID的数据源
**接口功能说明**: 该接口用于更新指定ID的数据源信息，支持更新名称、类型、连接信息、描述、状态等字段。如果更新了数据源类型，会重新构建连接字符串。如果将数据源设置为默认，会先将其他所有数据源设置为非默认。更新成功后返回更新后的数据源完整信息。

**请求体**:

```json
{
  "name": "更新的数据源",
  "description": "更新后的描述",
  "status": "active"
}
```

**返回格式**:

```json
{
  "type": "success",
  "data": {
    "id": 2,
    "name": "更新的数据源",
    "type": "mysql",
    "connection_string": "mysql://root:password@localhost:3306/test_db",
    "mysql_host": "localhost",
    "mysql_port": 3306,
    "mysql_database": "test_db",
    "mysql_username": "root",
    "mysql_password": "password",
    "vector_db_path": "/path/to/vectordb_12345678",
    "description": "更新后的描述",
    "status": "active",
    "is_default": false,
    "created_at": "2023-01-01 00:00:00",
    "updated_at": "2023-01-02 00:00:00"
  }
}
```

#### 6.1.4 删除数据源

**路径**: `/data_sources/<id>`
**方法**: DELETE
**功能**: 删除指定ID的数据源（默认数据源不能删除）
**接口功能说明**: 该接口用于删除指定ID的数据源。需要注意的是，默认数据源不能被删除，系统会返回错误提示。删除成功后返回成功消息，前端可以根据返回结果更新数据源列表。

**返回格式**:

```json
{
  "type": "success",
  "message": "Data source deleted successfully"
}
```

#### 6.1.5 测试数据源连接

**路径**: `/data_sources/test`
**方法**: POST
**功能**: 测试数据源连接是否成功
**接口功能说明**: 该接口用于测试数据源连接是否成功，支持MySQL和SQLite两种类型。对于MySQL，会尝试使用提供的连接信息建立连接；对于SQLite，会检查文件是否存在并尝试连接。测试成功返回成功消息，失败返回错误信息，前端可以根据返回结果提示用户连接状态。

**请求体**:

```json
{
  "type": "mysql",
  "mysql_host": "localhost",
  "mysql_port": 3306,
  "mysql_database": "test_db",
  "mysql_username": "root",
  "mysql_password": "password"
}
```

**返回格式**:

```json
{
  "type": "success",
  "message": "Connection successful"
}
```

#### 6.1.6 获取数据源的库表列表

**路径**: `/data_sources/<data_source_id>/tables`
**方法**: GET
**功能**: 获取指定数据源的库表列表
**接口功能说明**: 该接口用于获取指定数据源的库表列表，返回库表的基本信息，包括表名、DDL语句等。这些信息可以帮助用户了解数据源的结构，为后续的查询提供参考。如果数据源不存在或没有库表，会返回相应的错误信息或空列表。

**返回格式**:

```json
{
  "type": "tables",
  "data": [
    {
      "id": 1,
      "data_source_id": 1,
      "table_name": "Album",
      "table_ddl": "CREATE TABLE Album (AlbumId INTEGER PRIMARY KEY, Title TEXT, ArtistId INTEGER)",
      "created_at": "2023-01-01 00:00:00",
      "updated_at": "2023-01-01 00:00:00"
    }
  ]
}
```

#### 6.1.7 获取库表的结构信息

**路径**: `/data_sources/tables/<table_id>/structure`
**方法**: GET
**功能**: 获取指定库表的结构信息
**接口功能说明**: 该接口用于获取指定库表的详细结构信息，包括表的基本信息、列信息和索引信息。列信息包含列名、数据类型、描述、是否主键、是否可空等详细信息，索引信息包含索引名、包含的列、索引类型等。这些信息可以帮助用户更详细地了解表结构，为编写更准确的查询提供参考。

**返回格式**:

```json
{
  "type": "table_structure",
  "data": {
    "table_info": {
      "id": 1,
      "data_source_id": 1,
      "table_name": "Album",
      "table_ddl": "CREATE TABLE Album (AlbumId INTEGER PRIMARY KEY, Title TEXT, ArtistId INTEGER)",
      "created_at": "2023-01-01 00:00:00",
      "updated_at": "2023-01-01 00:00:00"
    },
    "columns": [
      {
        "name": "AlbumId",
        "type": "INTEGER",
        "description": "",
        "key": "PRI",
        "nullable": false,
        "default": null,
        "extra": ""
      },
      {
        "name": "Title",
        "type": "TEXT",
        "description": "",
        "key": "",
        "nullable": true,
        "default": null,
        "extra": ""
      }
    ],
    "indexes": [
      {
        "name": "PRIMARY",
        "columns": ["AlbumId"],
        "type": "BTREE"
      }
    ]
  }
}
```

#### 6.1.8 更新数据源的元数据

**路径**: `/data_sources/<data_source_id>/refresh_metadata`
**方法**: POST
**功能**: 更新指定数据源的元数据（库表结构等）
**接口功能说明**: 该接口用于更新指定数据源的元数据，包括库表结构、列信息等。对于MySQL数据源，会执行SHOW TABLES和SHOW FULL COLUMNS语句获取最新的表结构；对于SQLite数据源，会执行PRAGMA table_info语句获取表结构。更新过程中会自动处理新增、更新和删除的表和列，确保元数据与实际数据源保持一致。

**返回格式**:

```json
{
  "type": "success",
  "message": "已更新 5 个表的元数据"
}
```

### 6.2 自然语言处理接口

#### 6.2.1 生成示例问题

**路径**: `/generate_questions`
**方法**: GET
**功能**: 生成示例问题列表
**接口功能说明**: 该接口用于生成示例问题列表，这些问题基于当前数据源的结构和内容生成，用户可以直接点击这些问题进行查询，无需手动输入。示例问题可以帮助用户了解系统的查询能力和使用方式，提高用户体验。

**返回格式**:

```json
{
  "type": "question_list",
  "questions": [
    "查询所有专辑数量",
    "找出销量最高的歌曲",
    "按年份统计专辑数量"
  ],
  "header": "Here are some questions you can ask:"
}
```

#### 6.2.2 自然语言转SQL

**路径**: `/generate_sql`
**方法**: GET
**参数**: `question` - 自然语言问题
**功能**: 将自然语言问题转换为SQL语句
**接口功能说明**: 该接口是系统的核心功能之一，用于将用户输入的自然语言问题转换为SQL语句。接口会调用AI模型（如QianWenAI）来分析问题并生成相应的SQL语句，同时生成一个唯一的问题ID用于后续操作。生成的SQL语句会被缓存，以便后续执行和处理。

**返回格式**:

```json
{
  "type": "sql",
  "id": "12345678",
  "text": "SELECT COUNT(*) FROM Album"
}
```

#### 6.2.3 执行SQL查询

**路径**: `/run_sql`
**方法**: GET
**参数**: `id` - 问题ID（由generate_sql返回）
**功能**: 执行SQL查询并返回结果
**接口功能说明**: 该接口用于执行由generate_sql生成的SQL语句，并返回查询结果。接口会从缓存中获取SQL语句，执行查询后将结果缓存起来，以便后续的可视化和下载操作。返回的结果是前10条数据的JSON格式，适合前端展示。

**返回格式**:

```json
{
  "type": "df",
  "id": "12345678",
  "df": "[{\"COUNT(*)\": 347}]"
}
```

#### 6.2.4 下载CSV数据

**路径**: `/download_csv`
**方法**: GET
**参数**: `id` - 问题ID
**功能**: 下载查询结果为CSV文件
**接口功能说明**: 该接口用于将查询结果下载为CSV文件，方便用户保存和进一步分析数据。接口会从缓存中获取查询结果，转换为CSV格式后返回，浏览器会自动触发下载操作。

**返回**: CSV文件

#### 6.2.5 生成可视化图表

**路径**: `/generate_plotly_figure`
**方法**: GET
**参数**: `id` - 问题ID
**功能**: 生成数据可视化图表
**接口功能说明**: 该接口用于根据查询结果生成可视化图表，支持各种类型的图表（如柱状图、折线图、饼图等）。接口会调用AI模型生成Plotly代码，然后执行代码生成图表配置，最后将配置转换为JSON格式返回给前端。前端可以使用Plotly.js库渲染这些图表。

**返回格式**:

```json
{
  "type": "plotly_figure",
  "id": "12345678",
  "fig": "{\"data\": [...], \"layout\": {...}}"
}
```

#### 6.2.6 生成跟进问题

**路径**: `/generate_followup_questions`
**方法**: GET
**参数**: `id` - 问题ID
**功能**: 生成基于当前查询结果的跟进问题
**接口功能说明**: 该接口用于根据当前查询结果生成跟进问题，帮助用户进一步探索数据。接口会分析查询结果和原始问题，生成相关的后续问题，用户可以直接点击这些问题进行进一步查询，提高用户的数据分析效率。

**返回格式**:

```json
{
  "type": "question_list",
  "id": "12345678",
  "questions": [
    "查询2020年的专辑数量",
    "按艺术家统计专辑数量"
  ],
  "header": "Here are some followup questions you can ask:"
}
```

#### 6.2.7 加载历史问题

**路径**: `/load_question`
**方法**: GET
**参数**: `id` - 问题ID
**功能**: 加载历史问题的完整信息
**接口功能说明**: 该接口用于加载历史问题的完整信息，包括原始问题、生成的SQL语句、查询结果、可视化图表和跟进问题。接口会从缓存中获取这些信息，返回给前端后，前端可以重现整个查询过程和结果，方便用户回顾和分享历史查询。

**返回格式**:

```json
{
  "type": "question_cache",
  "id": "12345678",
  "question": "查询所有专辑数量",
  "sql": "SELECT COUNT(*) FROM Album",
  "df": "[{\"COUNT(*)\": 347}]",
  "fig": "{\"data\": [...], \"layout\": {...}}",
  "followup_questions": [
    "查询2020年的专辑数量",
    "按艺术家统计专辑数量"
  ]
}
```

#### 6.2.8 获取问题历史

**路径**: `/get_question_history`
**方法**: GET
**功能**: 获取所有历史问题
**接口功能说明**: 该接口用于获取所有历史问题的列表，包括问题内容和时间戳。前端可以根据这些信息展示历史查询记录，用户可以点击历史问题重新加载查询结果，方便用户回顾和重用之前的查询。

**返回格式**:

```json
{
  "type": "question_history",
  "questions": [
    {
      "id": "12345678",
      "question": "查询所有专辑数量",
      "timestamp": "2023-01-01 10:00:00"
    }
  ]
}
```

### 6.3 知识库管理接口

#### 6.3.1 获取训练数据

**路径**: `/get_training_data`
**方法**: GET
**功能**: 获取训练数据列表
**接口功能说明**: 该接口用于获取系统中的训练数据列表，这些数据包括用户通过反馈添加的问题和SQL语句对。训练数据是系统学习的基础，通过分析这些数据，系统可以不断改进SQL生成的准确性。接口返回前25条训练数据的详细信息，包括问题、SQL语句和数据类型。

**返回格式**:

```json
{
  "type": "df",
  "id": "training_data",
  "df": "[{\"id\": 1, \"question\": \"查询所有专辑数量\", \"sql\": \"SELECT COUNT(*) FROM Album\", \"training_data_type\": \"sql\"}]"
}
```

#### 6.3.2 删除训练数据

**路径**: `/remove_training_data`
**方法**: POST
**请求体**: `{"id": "1"}`
**功能**: 删除指定ID的训练数据
**接口功能说明**: 该接口用于删除指定ID的训练数据，当用户认为某些训练数据不正确或不再需要时，可以使用此接口删除。删除成功后返回成功标志，前端可以根据返回结果更新训练数据列表。

**返回格式**:

```json
{
  "success": true
}
```

#### 6.3.3 添加训练数据

**路径**: `/train`
**方法**: POST
**请求体**:

```json
{
  "question": "查询所有专辑数量",
  "sql": "SELECT COUNT(*) FROM Album",
  "ddl": "CREATE TABLE Album (AlbumId INTEGER PRIMARY KEY, Title TEXT, ArtistId INTEGER)",
  "documentation": "专辑表"
}
```

**功能**: 添加训练数据
**接口功能说明**: 该接口用于添加新的训练数据，包括问题、SQL语句、表结构定义和文档说明。训练数据会被存储到向量数据库中，用于系统学习和改进SQL生成的准确性。当用户对系统生成的SQL语句给予肯定反馈时，系统会自动调用此接口添加训练数据。

**返回格式**:

```json
{
  "id": "1"
}
```

## 7. 示例请求

### 7.1 自然语言转SQL示例

**请求**:
```
GET /api/v0/generate_sql?question=查询所有专辑数量
```

**响应**:
```json
{
  "type": "sql",
  "id": "12345678",
  "text": "SELECT COUNT(*) FROM Album"
}
```

### 7.2 执行SQL查询示例

**请求**:
```
GET /api/v0/run_sql?id=12345678
```

**响应**:
```json
{
  "type": "df",
  "id": "12345678",
  "df": "[{\"COUNT(*)\": 347}]"
}
```

### 7.3 添加训练数据示例

**请求**:
```
POST /api/v0/train
Content-Type: application/json

{
  "question": "查询所有专辑数量",
  "sql": "SELECT COUNT(*) FROM Album"
}
```

**响应**:
```json
{
  "id": "1"
}
```

## 8. 注意事项

1. 所有API接口的返回格式统一为JSON格式
2. 对于需要缓存的接口，会使用内存缓存存储临时数据
3. 数据源管理接口需要MySQL数据库支持
4. 自然语言处理接口需要AI模型支持
5. 知识库管理接口需要向量数据库支持

## 9. 版本信息

当前API版本: v0

API可能会在后续版本中进行调整和扩展，建议使用时参考最新文档。