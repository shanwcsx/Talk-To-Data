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

  async deleteDataSource(id) {
    const response = await apiClient.delete(`/data_sources/${id}`)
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
  }
}

export default api
