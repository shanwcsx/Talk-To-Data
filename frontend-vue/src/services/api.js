import axios from 'axios'

const API_BASE_URL = '/api/v0'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const api = {
  // 获取示例问题列表
  async generateQuestions() {
    const response = await apiClient.get('/generate_questions')
    return response.data
  },

  // 自然语言转 SQL
  async generateSql(question, dataSourceId) {
    const response = await apiClient.get('/generate_sql', {
      params: { question, data_source_id: dataSourceId }
    })
    return response.data
  },

  // 执行 SQL 查询
  async runSql(id) {
    const response = await apiClient.get('/run_sql', {
      params: { id }
    })
    return response.data
  },

  // 下载 CSV
  downloadCsv(id) {
    window.open(`${API_BASE_URL}/download_csv?id=${id}`, '_blank')
  },

  // 生成可视化图表
  async generatePlotlyFigure(id) {
    const response = await apiClient.get('/generate_plotly_figure', {
      params: { id }
    })
    return response.data
  },

  // 获取训练数据
  async getTrainingData(dataSourceId) {
    const response = await apiClient.get('/get_training_data', {
      params: { data_source_id: dataSourceId }
    })
    return response.data
  },

  // 删除训练数据
  async removeTrainingData(id, dataSourceId) {
    const response = await apiClient.post('/remove_training_data', { id, data_source_id: dataSourceId })
    return response.data
  },

  // 添加训练数据
  async train(data, dataSourceId) {
    const response = await apiClient.post('/train', { ...data, data_source_id: dataSourceId })
    return response.data
  },

  // 生成跟进问题
  async generateFollowupQuestions(id) {
    const response = await apiClient.get('/generate_followup_questions', {
      params: { id }
    })
    return response.data
  },

  // 加载历史问题
  async loadQuestion(id) {
    const response = await apiClient.get('/load_question', {
      params: { id }
    })
    return response.data
  },

  // 获取问题历史
  async getQuestionHistory(dataSourceId) {
    const response = await apiClient.get('/question_history', {
      params: { data_source_id: dataSourceId }
    })
    return response.data
  },

  // 数据源管理
  async getDataSources() {
    const response = await apiClient.get('/data_sources')
    return response.data
  },

  async addDataSource(data) {
    const response = await apiClient.post('/data_sources', data)
    return response.data
  },

  async updateDataSource(id, data) {
    const response = await apiClient.put(`/data_sources/${id}`, data)
    return response.data
  },

  // 批量创建相关API
  async getMySQLDatabases(params) {
    const response = await apiClient.post('/mysql/databases', params)
    return response.data
  },
  
  async getSQLiteFiles(dir) {
    const response = await apiClient.post('/sqlite/files', { directory: dir })
    return response.data
  },

  async testDataSource(data) {
    const response = await apiClient.post('/data_sources/test', data)
    return response.data
  },

  async getDataSourceTables(dataSourceId) {
    const response = await apiClient.get(`/data_sources/${dataSourceId}/tables`)
    return response.data
  },

  async getTableStructure(tableId) {
    const response = await apiClient.get(`/data_sources/tables/${tableId}/structure`)
    return response.data
  },

  async refreshMetadata(dataSourceId) {
    const response = await apiClient.post(`/data_sources/${dataSourceId}/refresh_metadata`)
    return response.data
  },

  // 从元数据更新知识库
  async updateKnowledgeFromMetadata(dataSourceId) {
    const response = await apiClient.post(`/data_sources/${dataSourceId}/update_knowledge`)
    return response.data
  },

  // 从元数据生成文档并更新知识库
  async updateDocumentationFromMetadata(dataSourceId) {
    const response = await apiClient.post(`/data_sources/${dataSourceId}/update_documentation`)
    return response.data
  },

  // 获取示例问题列表
  async getSampleQuestions(dataSourceId) {
    const response = await apiClient.get(`/data_sources/${dataSourceId}/sample_questions`)
    return response.data
  },

  // 添加示例问题
  async addSampleQuestion(questionData) {
    const response = await apiClient.post('/sample_questions', questionData)
    return response.data
  },

  // 更新示例问题
  async updateSampleQuestion(questionId, questionData) {
    const response = await apiClient.put(`/sample_questions/${questionId}`, questionData)
    return response.data
  },

  // 删除示例问题
  async deleteSampleQuestion(questionId) {
    const response = await apiClient.delete(`/sample_questions/${questionId}`)
    return response.data
  },

  // AI生成示例问题
  async generateSampleQuestions(data) {
    const response = await apiClient.post('/generate_sample_questions', data)
    return response.data
  },

  // 获取当前数据源
  async getCurrentDataSource() {
    const response = await apiClient.get('/current_data_source')
    return response.data
  },

  // 切换数据源
  async setDataSource(id) {
    const response = await apiClient.post(`/set_data_source/${id}`)
    return response.data
  },

  // 保存模型图
  async saveModelDiagram(dataSourceId, modelDiagram) {
    const response = await apiClient.put(`/data_sources/${dataSourceId}/model_diagram`, {
      model_diagram: modelDiagram
    })
    return response.data
  },

  // AI生成元数据描述
  async generateMetadataDescriptions(dataSourceId, prompt) {
    const response = await apiClient.post(`/data_sources/${dataSourceId}/generate_metadata_descriptions`, {
      prompt: prompt
    })
    return response.data
  },

  // 保存AI生成的元数据描述
  async saveMetadataDescriptions(dataSourceId, tables) {
    const response = await apiClient.post(`/data_sources/${dataSourceId}/save_metadata_descriptions`, {
      tables: tables
    })
    return response.data
  }
}

export default api
