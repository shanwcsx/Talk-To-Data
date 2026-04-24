import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/services/api'

export const useChatStore = defineStore('chat', () => {
  // State
  const messages = ref([])
  const currentQuestion = ref('')
  const isLoading = ref(false)
  const currentId = ref(null)
  const sampleQuestions = ref([])
  const followupQuestions = ref([])
  const questionHistory = ref([])
  const error = ref(null)

  // 数据源相关状态
  const dataSources = ref([])
  const currentDataSourceId = ref(null)
  const currentDataSource = ref(null)

  // Getters
  const hasMessages = computed(() => messages.value.length > 0)
  const lastMessage = computed(() => messages.value[messages.value.length - 1])

  // Actions
  async function loadDataSources() {
    try {
      const response = await api.getDataSources()
      if (response.type === 'data_sources') {
        dataSources.value = response.data
        // 如果没有选择数据源，选择默认数据源
        if (!currentDataSourceId.value && response.data.length > 0) {
          const defaultSource = response.data.find(s => s.is_default) || response.data[0]
          await switchDataSource(defaultSource.id)
        }
      }
    } catch (err) {
      console.error('加载数据源列表失败:', err)
    }
  }

  async function getCurrentDataSource() {
    try {
      const response = await api.getCurrentDataSource()
      if (response.type === 'current_data_source' && response.data_source_id) {
        currentDataSourceId.value = response.data_source_id
        currentDataSource.value = response.data_source
      }
    } catch (err) {
      console.error('获取当前数据源失败:', err)
    }
  }

  async function switchDataSource(id) {
    try {
      const response = await api.setDataSource(id)
      if (response.type === 'success') {
        currentDataSourceId.value = id
        currentDataSource.value = response.data_source
        // 切换数据源后清空聊天
        clearChat()
        // 重新加载示例问题
        await loadSampleQuestions()
        // 重新加载历史记录
        await loadQuestionHistory()
      }
    } catch (err) {
      console.error('切换数据源失败:', err)
      error.value = err.message
    }
  }

  async function loadSampleQuestions() {
    try {
      // 只有当 currentDataSourceId 不为 null 时才请求
      if (!currentDataSourceId.value) {
        return
      }
      const response = await api.getSampleQuestions(currentDataSourceId.value)
      if (response.type === 'sample_questions') {
        sampleQuestions.value = response.data || []
      }
    } catch (err) {
      console.error('加载示例问题失败:', err)
    }
  }

  async function askQuestion(question) {
    if (!question.trim() || isLoading.value) return

    isLoading.value = true
    error.value = null
    currentQuestion.value = question

    // 添加用户消息
    messages.value.push({
      type: 'user',
      content: question,
      timestamp: new Date()
    })

    try {
      // 1. 生成 SQL（传递当前数据源ID）
      const sqlResponse = await api.generateSql(question, currentDataSourceId.value)

      if (sqlResponse.type === 'error') {
        throw new Error(sqlResponse.error)
      }

      currentId.value = sqlResponse.id

      // 添加 SQL 消息
      messages.value.push({
        type: 'sql',
        content: sqlResponse.text,
        id: sqlResponse.id,
        timestamp: new Date()
      })

      // 2. 执行 SQL 获取数据
      const dataResponse = await api.runSql(sqlResponse.id)

      if (dataResponse.type === 'error') {
        throw new Error(dataResponse.error)
      }

      // 添加数据消息
      messages.value.push({
        type: 'data',
        content: JSON.parse(dataResponse.df),
        id: sqlResponse.id,
        timestamp: new Date()
      })

      // 3. 生成图表
      try {
        const chartResponse = await api.generatePlotlyFigure(sqlResponse.id)
        if (chartResponse.type === 'plotly_figure') {
          messages.value.push({
            type: 'chart',
            content: chartResponse.fig,
            id: sqlResponse.id,
            timestamp: new Date()
          })
        }
      } catch (chartErr) {
        console.log('图表生成失败:', chartErr)
      }

      // 4. 添加反馈询问消息
      messages.value.push({
        type: 'feedback',
        id: sqlResponse.id,
        timestamp: new Date()
      })

      // 5. 获取跟进问题
      try {
        const followupResponse = await api.generateFollowupQuestions(sqlResponse.id)
        if (followupResponse.type === 'question_list') {
          followupQuestions.value = followupResponse.questions || []
        }
      } catch (followupErr) {
        console.log('跟进问题生成失败:', followupErr)
      }

      // 6. 更新历史记录
      await loadQuestionHistory()

    } catch (err) {
      error.value = err.message
      messages.value.push({
        type: 'error',
        content: err.message,
        timestamp: new Date()
      })
    } finally {
      isLoading.value = false
      currentQuestion.value = ''
    }
  }

  async function loadQuestionHistory() {
    try {
      // 只有当 currentDataSourceId 不为 null 时才请求
      if (!currentDataSourceId.value) {
        return
      }
      const response = await api.getQuestionHistory(currentDataSourceId.value)
      if (response.type === 'question_history') {
        questionHistory.value = response.questions || []
      }
    } catch (err) {
      console.error('加载历史记录失败:', err)
    }
  }

  async function loadPreviousQuestion(id) {
    try {
      isLoading.value = true
      const response = await api.loadQuestion(id)

      if (response.type === 'question_cache') {
        // 清空当前消息，加载历史消息
        messages.value = []

        messages.value.push({
          type: 'user',
          content: response.question,
          timestamp: new Date()
        })

        messages.value.push({
          type: 'sql',
          content: response.sql,
          id: id,
          timestamp: new Date()
        })

        messages.value.push({
          type: 'data',
          content: JSON.parse(response.df),
          id: id,
          timestamp: new Date()
        })

        if (response.fig) {
          messages.value.push({
            type: 'chart',
            content: response.fig,
            id: id,
            timestamp: new Date()
          })
        }

        currentId.value = id
        followupQuestions.value = response.followup_questions || []
      }
    } catch (err) {
      console.error('加载历史问题失败:', err)
    } finally {
      isLoading.value = false
    }
  }

  function downloadCurrentCsv() {
    if (currentId.value) {
      api.downloadCsv(currentId.value)
    }
  }

  function clearChat() {
    messages.value = []
    currentId.value = null
    followupQuestions.value = []
    error.value = null
  }

  async function handleFeedback(messageId, isCorrect) {
    try {
      // 找到对应的用户问题和SQL消息
      const sqlMessage = messages.value.find(msg => msg.id === messageId && msg.type === 'sql')
      if (!sqlMessage) return

      // 找到SQL消息之前的最后一条用户消息
      const userMessage = messages.value
        .filter(msg => msg.type === 'user' && msg.timestamp < sqlMessage.timestamp)
        .pop()

      const feedbackMessage = messages.value.find(msg => msg.id === messageId && msg.type === 'feedback')

      if (userMessage && sqlMessage && feedbackMessage) {
        const question = userMessage.content
        const sql = sqlMessage.content

        // 更新反馈询问消息，标记为已回答
        feedbackMessage.answered = true
        feedbackMessage.feedback = isCorrect

        let feedbackResult = ''
        if (isCorrect) {
          // 如果用户认为正确，将问题和SQL添加到training data
          await api.train({ question, sql }, currentDataSourceId.value)
          feedbackResult = '感谢反馈！已将此问题和SQL添加到训练数据中。'
        } else {
          feedbackResult = '感谢反馈！我们会根据您的反馈改进系统。'
        }

        // 添加反馈结果消息
        messages.value.push({
          type: 'feedback_result',
          content: feedbackResult,
          id: messageId,
          timestamp: new Date()
        })
      }
    } catch (err) {
      console.error('处理反馈失败:', err)
      // 添加错误消息
      messages.value.push({
        type: 'error',
        content: '处理反馈失败: ' + err.message,
        timestamp: new Date()
      })
    }
  }

  return {
    // State
    messages,
    currentQuestion,
    isLoading,
    currentId,
    sampleQuestions,
    followupQuestions,
    questionHistory,
    error,
    // 数据源相关状态
    dataSources,
    currentDataSourceId,
    currentDataSource,
    // Getters
    hasMessages,
    lastMessage,
    // Actions
    loadDataSources,
    getCurrentDataSource,
    switchDataSource,
    loadSampleQuestions,
    askQuestion,
    loadQuestionHistory,
    loadPreviousQuestion,
    downloadCurrentCsv,
    clearChat,
    handleFeedback
  }
})