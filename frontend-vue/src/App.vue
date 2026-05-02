<template>
  <div class="app h-screen bg-gray-50 dark:bg-gray-900 flex flex-col overflow-hidden">
    <!-- Header - 固定顶部 -->
    <header class="flex-shrink-0 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <img src="/images/dog.png" alt="Logo" class="h-8 w-8 rounded-lg" />
          <h1 class="text-xl font-bold text-gray-900 dark:text-white">
            飞翔AI <span class="text-primary-600">Talk To Data</span>
          </h1>
        </div>
        
        <div class="flex items-center gap-3">
          <button
            @click="toggleTheme"
            class="p-2 rounded-lg text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <svg v-if="isDark" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path>
            </svg>
            <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path>
            </svg>
          </button>
          
          <button
            @click="chatStore.clearChat"
            v-if="!isAdminPage && chatStore.hasMessages"
            class="px-3 py-1.5 text-sm text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
          >
            清空对话
          </button>
          
          <button
            @click="isAdminPage = !isAdminPage"
            class="px-3 py-1.5 text-sm text-gray-600 dark:text-gray-400 hover:text-primary-600 dark:hover:text-primary-400 hover:bg-primary-50 dark:hover:bg-primary-900/20 rounded-lg transition-colors flex items-center gap-1"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"></path>
            </svg>
            {{ isAdminPage ? '返回对话' : '后台管理' }}
          </button>
        </div>
      </div>
    </header>

    <!-- Main Content - 占满剩余空间 -->
    <main class="flex-1 overflow-hidden">
      <!-- 对话页面 -->
      <div v-if="!isAdminPage" class="flex h-full overflow-hidden">
        <!-- Sidebar - 固定左侧，内部可滚动 -->
        <aside class="w-80 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 flex flex-col hidden lg:flex">
          <!-- 可滚动区域 -->
          <div class="flex-1 overflow-y-auto p-4 space-y-4">
            <!-- 数据源选择器 -->
            <div class="mb-4">
              <div class="flex items-center justify-between mb-3">
                <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider">
                  选择数据源
                </h3>
                <button
                  @click="openSchemaDiagram"
                  :disabled="!selectedDataSource"
                  class="p-1.5 text-gray-500 hover:text-primary-600 dark:text-gray-400 dark:hover:text-primary-400 disabled:opacity-50 disabled:cursor-not-allowed rounded-md hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                  title="模型图"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2"></path>
                  </svg>
                </button>
              </div>
              <select
                v-model="selectedDataSourceId"
                @change="handleDataSourceChange"
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option v-for="source in dataSources.filter(s => s.status === 'active')" :key="source.id" :value="source.id">
                  {{ source.name }} ({{ source.type === 'mysql' ? 'MySQL' : 'SQLite' }})
                </option>
              </select>
            </div>
            
            <!-- Sample Questions -->
            <div class="mb-4 pb-4 border-b border-gray-200 dark:border-gray-700">
              <div class="question-list">
                <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 uppercase tracking-wider">
                  示例问题
                </h3>
                <div class="space-y-2">
                  <button
                    v-for="(question, index) in (showAllSampleQuestions ? chatStore.sampleQuestions : chatStore.sampleQuestions.slice(0, 6))"
                    :key="question.id || index"
                    @click="handleQuestionSelect(question.question || question)"
                    class="w-full text-left p-3 rounded-lg bg-gray-50 dark:bg-gray-800 hover:bg-primary-50 dark:hover:bg-primary-900/20 border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-700 transition-all group"
                    :disabled="chatStore.isLoading"
                  >
                    <p class="text-sm text-gray-700 dark:text-gray-300 group-hover:text-primary-700 dark:group-hover:text-primary-400 line-clamp-2">
                      {{ question.question || question }}
                    </p>
                  </button>
                </div>
                <div v-if="chatStore.sampleQuestions.length === 0" class="text-center py-4 text-gray-500 text-sm">
                  暂无问题
                </div>
                <button
                  v-if="chatStore.sampleQuestions.length > 6"
                  @click="showAllSampleQuestions = !showAllSampleQuestions"
                  class="w-full mt-3 text-center text-sm text-primary-600 dark:text-primary-400 hover:underline"
                >
                  {{ showAllSampleQuestions ? '收起' : '更多 (' + (chatStore.sampleQuestions.length - 6) + ')' }}
                </button>
              </div>
            </div>

            <!-- Follow-up Questions -->
            <div class="mb-4 pb-4 border-b border-gray-200 dark:border-gray-700" v-if="chatStore.followupQuestions.length > 0">
              <QuestionList
                :questions="chatStore.followupQuestions"
                title="跟进问题"
                :disabled="chatStore.isLoading"
                @select="handleQuestionSelect"
              />
            </div>

            <!-- Question History -->
            <div>
              <h3 class="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 uppercase tracking-wider">
                历史记录
              </h3>
              <div class="space-y-2">
                <button
                  v-for="item in chatStore.questionHistory"
                  :key="item.id"
                  @click="chatStore.loadPreviousQuestion(item.id)"
                  class="w-full text-left p-3 rounded-lg bg-gray-50 dark:bg-gray-800 hover:bg-primary-50 dark:hover:bg-primary-900/20 border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-700 transition-all group"
                >
                  <p class="text-sm text-gray-700 dark:text-gray-300 group-hover:text-primary-700 dark:group-hover:text-primary-400 line-clamp-2">
                    {{ item.question }}
                  </p>
                  <span class="text-xs text-gray-400 mt-1 block">
                    {{ formatTime(item.timestamp) }}
                  </span>
                </button>
              </div>
              <div v-if="chatStore.questionHistory.length === 0" class="text-center py-4 text-gray-500 text-sm">
                暂无历史记录
              </div>
            </div>
          </div>
        </aside>

        <!-- Chat Area - 中间区域 -->
        <div class="flex-1 flex flex-col bg-gray-50 dark:bg-gray-900 overflow-hidden">
          <!-- Messages - 可滚动区域 -->
          <div ref="messagesContainer" class="flex-1 overflow-y-auto p-4 space-y-4">
            <!-- Welcome Message -->
            <div v-if="!chatStore.hasMessages" class="text-center py-12">
              <div class="max-w-md mx-auto">
                <img src="/images/dog.png" alt="Welcome" class="h-16 w-16 mx-auto mb-4 rounded-2xl" />
                <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-2">
                  欢迎使用 Talk To Data
                </h2>
                <p class="text-gray-600 dark:text-gray-400 mb-6">
                  通过自然语言与数据库对话，轻松查询和分析数据
                </p>
                <div class="flex flex-wrap gap-2 justify-center">
                  <button
                    v-for="question in chatStore.sampleQuestions.slice(0, 3)"
                    :key="question.id || question"
                    @click="handleQuestionSelect(question.question || question)"
                    class="px-4 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-full text-sm text-gray-700 dark:text-gray-300 hover:border-primary-500 hover:text-primary-600 dark:hover:text-primary-400 transition-colors"
                  >
                    {{ question.question || question }}
                  </button>
                </div>
              </div>
            </div>

            <!-- Chat Messages -->
            <template v-else>
              <ChatMessage
                v-for="(message, index) in chatStore.messages"
                :key="index"
                :message="message"
                @download="chatStore.downloadCurrentCsv"
                @feedback="chatStore.handleFeedback"
              />
            </template>

            <!-- Loading Indicator -->
            <div v-if="chatStore.isLoading" class="flex justify-center py-4">
              <div class="flex items-center gap-2 text-gray-500">
                <svg class="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span class="text-sm">AI 正在思考...</span>
              </div>
            </div>
          </div>

          <!-- Input Area - 固定在底部 -->
          <div class="flex-shrink-0">
            <ChatInput
              v-model="inputText"
              :is-loading="chatStore.isLoading"
              @send="handleSend"
            />
          </div>
        </div>
      </div>

      <!-- 后台管理页面 -->
      <div v-else class="h-full flex overflow-hidden">
        <!-- 左侧菜单栏 -->
        <aside class="w-64 bg-gray-100 dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800">
          <div class="p-4 border-b border-gray-200 dark:border-gray-800">
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white">后台管理</h3>
          </div>
          <nav class="p-4">
            <ul class="space-y-2">
              <li>
                <button 
                  @click="activeMenu = 'user'"
                  class="w-full text-left px-3 py-2 rounded-lg transition-colors flex items-center gap-2"
                  :class="activeMenu === 'user' ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-800'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                  </svg>
                  用户管理
                </button>
              </li>
              <li>
                <button 
                  @click="activeMenu = 'data-source'"
                  class="w-full text-left px-3 py-2 rounded-lg transition-colors flex items-center gap-2"
                  :class="activeMenu === 'data-source' ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-800'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8-4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"/>
                  </svg>
                  数据源管理
                </button>
              </li>
              <li>
                <button 
                  @click="activeMenu = 'metadata'"
                  class="w-full text-left px-3 py-2 rounded-lg transition-colors flex items-center gap-2"
                  :class="activeMenu === 'metadata' ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-800'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                  </svg>
                  元数据管理
                </button>
              </li>
              <li>
                <button 
                  @click="activeMenu = 'knowledge-base'"
                  class="w-full text-left px-3 py-2 rounded-lg transition-colors flex items-center gap-2"
                  :class="activeMenu === 'knowledge-base' ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-800'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"></path>
                  </svg>
                  知识库管理
                </button>
              </li>
              <li>
                <button 
                  @click="activeMenu = 'sample-questions'"
                  class="w-full text-left px-3 py-2 rounded-lg transition-colors flex items-center gap-2"
                  :class="activeMenu === 'sample-questions' ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : 'text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-800'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                  </svg>
                  示例问题管理
                </button>
              </li>
            </ul>
          </nav>
        </aside>
        
        <!-- 右侧功能区 -->
        <div class="flex-1 overflow-y-auto p-6">
          <!-- 知识库管理 -->
          <div v-if="activeMenu === 'knowledge-base'">
            <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-6">知识库管理</h2>
            <KnowledgeBase />
          </div>
          
          <!-- 用户管理（暂未实现） -->
          <div v-else-if="activeMenu === 'user'" class="h-full flex items-center justify-center">
            <div class="text-center">
              <div class="text-6xl text-gray-300 dark:text-gray-600 mb-4">
                <svg class="mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24" width="80" height="80">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                </svg>
              </div>
              <h3 class="text-xl font-semibold text-gray-900 dark:text-white mb-2">功能暂未实现</h3>
              <p class="text-gray-600 dark:text-gray-400">用户管理功能正在开发中，敬请期待</p>
            </div>
          </div>
          
          <!-- 数据源管理 -->
          <div v-else-if="activeMenu === 'data-source'">
            <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-6">数据源管理</h2>
            <DataSourceManager />
          </div>
          
          <!-- 示例问题管理 -->
          <div v-else-if="activeMenu === 'sample-questions'" class="h-full flex overflow-hidden">
            <!-- 左侧数据源目录 -->
            <div class="w-1/4 border-r border-gray-200 dark:border-gray-700 p-4 overflow-y-auto">
              <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">数据源目录</h3>
              <!-- 数据源列表 -->
              <div class="space-y-1">
                <template v-for="source in dataSources" :key="source.id">
                  <div 
                    class="py-2 px-3 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer flex items-center"
                    :class="selectedDataSource?.id === source.id ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : ''"
                    @click="handleSampleQuestionsDataSourceClick(source)"
                  >
                    <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8-4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4"/>
                    </svg>
                    {{ source.name }}
                  </div>
                </template>
                <div v-if="dataSources.length === 0" class="py-4 text-center text-gray-500 dark:text-gray-400 text-sm">
                  暂无数据源
                </div>
              </div>
            </div>
            
            <!-- 右侧示例问题列表 -->
            <div class="flex-1 p-6 overflow-y-auto">
              <!-- 未选择数据源时显示 -->
              <div v-if="!selectedDataSource" class="h-full flex items-center justify-center">
                <div class="text-center">
                  <div class="text-6xl text-gray-300 dark:text-gray-600 mb-4">
                    <svg class="mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24" width="80" height="80">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                  </div>
                  <h3 class="text-xl font-semibold text-gray-900 dark:text-white mb-2">请选择数据源</h3>
                  <p class="text-gray-600 dark:text-gray-400">从左侧选择一个数据源查看其示例问题</p>
                </div>
              </div>
              
              <!-- 选择数据源后显示示例问题列表 -->
              <div v-else class="h-full">
                <div class="flex items-center justify-between mb-6">
                  <h3 class="text-xl font-semibold text-gray-900 dark:text-white">
                    {{ selectedDataSource.name }} 的示例问题
                  </h3>
                  <div class="flex gap-3">
                    <button 
                      class="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors flex items-center gap-2"
                      @click="handleAIGenerateSampleQuestions"
                    >
                      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                      </svg>
                      AI生成示例问题
                    </button>
                    <button 
                      class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors flex items-center gap-2"
                      @click="handleAddSampleQuestion"
                    >
                      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path>
                      </svg>
                      添加示例问题
                    </button>
                  </div>
                </div>
                
                <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                  <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left text-gray-500 dark:text-gray-400">
                      <thead class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400">
                        <tr>
                          <th scope="col" class="px-6 py-3">问题</th>
                          <th scope="col" class="px-6 py-3">SQL</th>
                          <th scope="col" class="px-6 py-3">涉及的表</th>
                          <th scope="col" class="px-6 py-3">状态</th>
                          <th scope="col" class="px-6 py-3">操作</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="question in sampleQuestions" :key="question.id" class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700">
                          <td class="px-6 py-4 font-medium text-gray-900 dark:text-white">{{ question.question }}</td>
                          <td class="px-6 py-4 max-w-md truncate" :title="question.question_sql">{{ question.question_sql || '-' }}</td>
                          <td class="px-6 py-4">
                            <div v-if="question.table_list" class="flex flex-wrap gap-1">
                              <span 
                                v-for="(table, index) in JSON.parse(question.table_list)" 
                                :key="index"
                                class="px-2 py-1 text-xs bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-200 rounded"
                              >
                                {{ table }}
                              </span>
                            </div>
                            <span v-else class="text-gray-400">-</span>
                          </td>
                          <td class="px-6 py-4">
                            <span :class="{
                              'px-2 py-1 text-xs font-medium rounded-full': true,
                              'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200': question.is_active,
                              'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200': !question.is_active
                            }">
                              {{ question.is_active ? '激活' : '未激活' }}
                            </span>
                          </td>
                          <td class="px-6 py-4">
                            <button 
                              class="text-blue-600 dark:text-blue-400 hover:underline mr-4"
                              @click="handleEditSampleQuestion(question)"
                            >
                              编辑
                            </button>
                            <button 
                              class="text-red-600 dark:text-red-400 hover:underline"
                              @click="handleDeleteSampleQuestion(question)"
                            >
                              删除
                            </button>
                          </td>
                        </tr>
                        <tr v-if="sampleQuestions.length === 0">
                          <td colspan="5" class="px-6 py-8 text-center text-gray-500 dark:text-gray-400">
                            暂无示例问题
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 元数据管理 -->
          <div v-else-if="activeMenu === 'metadata'" class="h-full flex overflow-hidden">
            <!-- 左侧目录树 -->
            <div class="w-1/4 border-r border-gray-200 dark:border-gray-700 p-4 overflow-y-auto">
              <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">数据源目录</h3>
              <!-- 目录树 -->
              <div class="space-y-1">
                <!-- 根节点：数据源 -->
                <div 
                  class="font-medium text-gray-900 dark:text-white mb-2 py-2 px-3 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer flex items-center"
                  @click="toggleRoot"
                >
                  <svg class="w-4 h-4 mr-2 transition-transform" :class="rootExpanded ? 'transform rotate-90' : ''" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                  </svg>
                  数据源
                </div>
                <!-- 数据源子节点 -->
                <div v-if="rootExpanded" class="pl-4 space-y-1">
                  <template v-for="source in dataSources" :key="source.id">
                    <div 
                      class="py-2 px-3 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer flex items-center"
                      :class="selectedDataSource?.id === source.id ? 'bg-primary-100 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400' : ''"
                      @click="handleDataSourceClick(source)"
                    >
                      <svg class="w-4 h-4 mr-2 transition-transform" :class="expandedDataSourceId === source.id ? 'transform rotate-90' : ''" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                      </svg>
                      {{ source.name }}
                    </div>
                    <!-- 库表节点（展开的数据源下的库表） -->
                    <div v-if="expandedDataSourceId === source.id && tables.length > 0" class="pl-8 mt-1 space-y-1 border-l-2 border-gray-300 dark:border-gray-600">
                      <div 
                        v-for="table in tables" 
                        :key="table.id" 
                        class="py-2 px-3 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer text-sm"
                        :class="selectedTable?.id === table.id ? 'bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400' : ''"
                        @click.stop="handleTableClick(table)"
                      >
                        {{ table.table_name }}
                      </div>
                    </div>
                  </template>
                  <div v-if="dataSources.length === 0" class="py-4 text-center text-gray-500 dark:text-gray-400 text-sm">
                    暂无数据源
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 右侧功能区 -->
            <div class="flex-1 p-6 overflow-y-auto">
              <!-- 数据源列表（未选择数据源时显示） -->
              <div v-if="!selectedDataSource" class="h-full">
                <h3 class="text-xl font-semibold text-gray-900 dark:text-white mb-4">数据源列表</h3>
                <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                  <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left text-gray-500 dark:text-gray-400">
                      <thead class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400">
                        <tr>
                          <th scope="col" class="px-6 py-3">名称</th>
                          <th scope="col" class="px-6 py-3">类型</th>
                          <th scope="col" class="px-6 py-3">状态</th>
                          <th scope="col" class="px-6 py-3">描述</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="source in dataSources" :key="source.id" class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700">
                          <td class="px-6 py-4 font-medium text-gray-900 dark:text-white">{{ source.name }}</td>
                          <td class="px-6 py-4">{{ source.type === 'mysql' ? 'MySQL' : 'SQLite' }}</td>
                          <td class="px-6 py-4">
                            <span :class="{
                              'px-2 py-1 text-xs font-medium rounded-full': true,
                              'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200': source.status === 'active',
                              'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200': source.status === 'inactive'
                            }">
                              {{ source.status === 'active' ? '活跃' : '非活跃' }}
                            </span>
                          </td>
                          <td class="px-6 py-4 max-w-xs truncate" :title="source.description">{{ source.description || '-' }}</td>
                        </tr>
                        <tr v-if="dataSources.length === 0">
                          <td colspan="4" class="px-6 py-8 text-center text-gray-500 dark:text-gray-400">
                            暂无数据源
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
              
              <!-- 库表列表（选择数据源时显示） -->
              <div v-else-if="!selectedTable" class="h-full">
                <div class="flex items-center justify-between mb-4">
                  <h3 class="text-xl font-semibold text-gray-900 dark:text-white">
                    {{ selectedDataSource.name }} 的库表
                  </h3>
                  <div class="flex gap-3">
                    <button 
                      class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
                      @click="openSchemaDiagram"
                      :disabled="!selectedDataSource"
                    >
                      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2"></path>
                      </svg>
                      模型图
                    </button>
                    <button 
                      class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                      @click="handleRefreshMetadata"
                    >
                      更新元数据
                    </button>
                    <button 
                      class="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors flex items-center gap-2"
                      @click="showAIFillMetadata = true"
                      :disabled="!selectedDataSource"
                    >
                      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
                      </svg>
                      AI补填元数据
                    </button>
                  </div>
                </div>
                <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                  <div class="overflow-x-auto">
                    <table class="w-full text-sm text-left text-gray-500 dark:text-gray-400">
                      <thead class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400">
                        <tr>
                          <th scope="col" class="px-6 py-3">表名</th>
                          <th scope="col" class="px-6 py-3">描述</th>
                          <th scope="col" class="px-6 py-3">操作</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="table in tables" :key="table.id" class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700">
                          <td class="px-6 py-4 font-medium text-gray-900 dark:text-white">{{ table.table_name }}</td>
                          <td class="px-6 py-4 max-w-xs truncate" :title="table.table_description">{{ table.table_description || '-' }}</td>
                          <td class="px-6 py-4">
                            <button class="text-blue-600 dark:text-blue-400 hover:underline mr-4">查看</button>
                            <button class="text-green-600 dark:text-green-400 hover:underline">编辑</button>
                          </td>
                        </tr>
                        <tr v-if="tables.length === 0">
                          <td colspan="3" class="px-6 py-8 text-center text-gray-500 dark:text-gray-400">
                            暂无库表
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
              
              <!-- 库表结构（选择库表时显示） -->
              <div v-else class="h-full">
                <div class="flex items-center justify-between mb-4">
                  <div class="flex items-center space-x-4">
                    <button 
                      class="px-3 py-1 text-sm bg-gray-200 dark:bg-gray-700 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
                      @click="selectedTable = null"
                    >
                      ← 返回
                    </button>
                    <h3 class="text-xl font-semibold text-gray-900 dark:text-white">
                      {{ selectedTable.table_name }} - 表结构
                    </h3>
                  </div>
                </div>
                
                <!-- 字段信息 -->
                <div class="mb-6">
                  <h4 class="text-lg font-semibold text-gray-900 dark:text-white mb-3">字段信息</h4>
                  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                    <div class="overflow-x-auto">
                      <table class="w-full text-sm text-left text-gray-500 dark:text-gray-400">
                        <thead class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400">
                          <tr>
                            <th scope="col" class="px-4 py-3">字段名</th>
                            <th scope="col" class="px-4 py-3">类型</th>
                            <th scope="col" class="px-4 py-3">描述</th>
                            <th scope="col" class="px-4 py-3">键</th>
                            <th scope="col" class="px-4 py-3">可空</th>
                            <th scope="col" class="px-4 py-3">外键</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="col in tableStructure?.columns" :key="col.name" class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700">
                            <td class="px-4 py-3 font-medium text-gray-900 dark:text-white">{{ col.name }}</td>
                            <td class="px-4 py-3 font-mono text-xs">{{ col.type }}</td>
                            <td class="px-4 py-3">{{ col.description }}</td>
                            <td class="px-4 py-3">{{ col.key || '-' }}</td>
                            <td class="px-4 py-3">{{ col.nullable ? '是' : '否' }}</td>
                            <td class="px-4 py-3">
                              <template v-if="col.is_foreign_key && col.foreign_table && col.foreign_column">
                                {{ col.foreign_table }}.{{ col.foreign_column }}
                              </template>
                              <template v-else>
                                -
                              </template>
                            </td>
                          </tr>
                          <tr v-if="!tableStructure?.columns || tableStructure.columns.length === 0">
                            <td colspan="6" class="px-6 py-8 text-center text-gray-500 dark:text-gray-400">
                              暂无字段信息
                            </td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
                
                <!-- 索引信息 -->
                <div>
                  <h4 class="text-lg font-semibold text-gray-900 dark:text-white mb-3">索引信息</h4>
                  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                    <div class="overflow-x-auto">
                      <table class="w-full text-sm text-left text-gray-500 dark:text-gray-400">
                        <thead class="text-xs text-gray-700 uppercase bg-gray-50 dark:bg-gray-700 dark:text-gray-400">
                          <tr>
                            <th scope="col" class="px-4 py-3">索引名</th>
                            <th scope="col" class="px-4 py-3">列</th>
                            <th scope="col" class="px-4 py-3">类型</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="idx in tableStructure?.indexes" :key="idx.name" class="bg-white border-b dark:bg-gray-800 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700">
                            <td class="px-4 py-3 font-medium text-gray-900 dark:text-white">{{ idx.name }}</td>
                            <td class="px-4 py-3 font-mono text-xs">{{ idx.columns.join(', ') }}</td>
                            <td class="px-4 py-3 font-mono text-xs">{{ idx.type }}</td>
                          </tr>
                          <tr v-if="!tableStructure?.indexes || tableStructure.indexes.length === 0">
                            <td colspan="3" class="px-6 py-8 text-center text-gray-500 dark:text-gray-400">
                              暂无索引信息
                            </td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
  
  <!-- 模型图弹窗 -->
  <div v-if="showSchemaDiagram" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-xl w-11/12 max-w-6xl max-h-[90vh] flex flex-col">
      <!-- 弹窗标题 -->
      <div class="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
          {{ selectedDataSource?.name }} 数据模型图
        </h3>
        <div class="flex items-center gap-2">
          <button
            class="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300"
            @click="showSchemaDiagram = false"
          >
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
          </button>
        </div>
      </div>
      
      <!-- 模型图容器 -->
      <div class="flex-1 overflow-auto p-4">
        <div class="relative w-full min-h-[600px] bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-700">
          <!-- 加载状态 -->
          <div v-if="isLoadingSchemaDiagram" class="flex items-center justify-center h-full">
            <div class="text-center">
              <div class="animate-spin h-8 w-8 border-4 border-primary-500 border-t-transparent rounded-full mx-auto mb-4"></div>
              <p class="text-gray-500 dark:text-gray-400">正在加载模型图...</p>
            </div>
          </div>
          <!-- 模型图将在这里绘制 -->
          <div v-else-if="schemaData.tables.length === 0" class="flex items-center justify-center h-full">
            <p class="text-gray-500 dark:text-gray-400">暂无模型图数据</p>
          </div>
          <div v-else class="relative" ref="schemaDiagramContainer">
            <!-- 关系线 - 放在表的下方 -->
            <svg class="absolute top-0 left-0 w-full h-full pointer-events-none z-5" v-if="schemaData.relationships && schemaData.relationships.length > 0">
              <defs>
                <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
                  <polygon points="0 0, 10 3.5, 0 7" fill="#0070C0" />
                </marker>
              </defs>
              <path 
                v-for="(rel, index) in schemaData.relationships" 
                :key="rel.id || index"
                :d="rel.path"
                stroke="#0070C0"
                stroke-width="1.5"
                fill="none"
                marker-end="url(#arrowhead)"
              />
            </svg>
            
            <!-- 表节点 - ERWIN/PowerDesigner物理模型样式 -->
            <div
              v-for="(table, index) in schemaData.tables"
              :key="table.id"
              class="absolute bg-white dark:bg-gray-800 border-2 border-gray-400 dark:border-gray-500 rounded shadow-md overflow-hidden cursor-move"
              :style="{
                left: (table.position?.left ?? (index * 250 % 800)) + 'px',
                top: (table.position?.top ?? Math.floor(index / 3) * 200) + 'px',
                minWidth: '220px',
                zIndex: 10
              }"
              @mousedown="onMouseDown($event, table.id)"
            >
              <!-- 表头 - ERWIN风格 -->
              <div class="bg-gradient-to-r from-blue-600 to-blue-700 px-3 py-2 border-b border-blue-800">
                <div class="flex items-center gap-2">
                  <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M3 14h18m-9-4v8m-7 0h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span class="font-bold text-white text-sm">{{ table.name }}</span>
                </div>
              </div>
              <!-- 字段列表 - 简化版 -->
              <div class="text-xs">
                <template v-if="table.columns && table.columns.length > 0">
                  <div
                    v-for="(column, colIndex) in table.columns"
                    :key="column.name || colIndex"
                    class="px-3 py-1.5 border-b border-gray-200 dark:border-gray-700 flex items-center gap-2"
                    :class="{
                      'bg-yellow-50 dark:bg-yellow-900/20': column.key === 'PRI',
                      'bg-green-50 dark:bg-green-900/20': column.is_foreign_key
                    }"
                  >
                    <span class="flex-1 text-gray-800 dark:text-gray-200" :class="{ 'font-bold text-blue-600 dark:text-blue-400': column.key === 'PRI' }">
                      {{ column.name }}
                    </span>
                    <div class="flex gap-1">
                      <span v-if="column.key === 'PRI'" class="text-orange-500 text-xs font-bold" title="主键">PK</span>
                      <span v-if="column.is_foreign_key" class="text-green-600 text-xs font-bold" title="外键">FK</span>
                    </div>
                  </div>
                </template>
                <div v-else class="px-3 py-2 text-gray-500 dark:text-gray-400 text-center">
                  暂无字段信息
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 弹窗底部 -->
      <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex justify-end">
        <button 
          class="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          @click="showSchemaDiagram = false"
        >
          关闭
        </button>
      </div>
    </div>
  </div>
  
  <!-- AI补填元数据弹窗 -->
  <div v-if="showAIFillMetadata" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-xl w-11/12 max-w-4xl max-h-[90vh] flex flex-col">
      <!-- 弹窗标题 -->
      <div class="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
          AI补填元数据
        </h3>
        <button
          class="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300"
          @click="showAIFillMetadata = false"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      </div>

      <!-- 弹窗内容 -->
      <div class="flex-1 overflow-auto p-6">
        <!-- 提示词输入 -->
        <div class="mb-6">
          <label for="aiFillPrompt" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            补充提示词（可选）
          </label>
          <textarea
            id="aiFillPrompt"
            v-model="aiFillPrompt"
            rows="3"
            class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
            placeholder="例如：重点关注订单相关的表，使用更详细的描述风格..."
            :disabled="aiFillGenerating"
          ></textarea>
          <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">
            提供补充说明可以帮助AI生成更符合需求的描述
          </p>
        </div>

        <!-- 生成按钮和进度 -->
        <div class="mb-6 flex justify-end">
          <button
            class="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            @click="handleGenerateMetadataDescriptions"
            :disabled="aiFillGenerating || !selectedDataSource"
          >
            <svg v-if="aiFillGenerating" class="w-4 h-4 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            {{ aiFillGenerating ? '生成中...' : '开始生成' }}
          </button>
        </div>

        <!-- 进度显示 -->
        <div v-if="aiFillProgress" class="mb-6 p-4 bg-blue-50 dark:bg-blue-900/30 border border-blue-200 dark:border-blue-800 rounded-lg">
          <p class="text-blue-700 dark:text-blue-300">{{ aiFillProgress }}</p>
        </div>

        <!-- 错误显示 -->
        <div v-if="aiFillError" class="mb-6 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-red-700 dark:text-red-300">{{ aiFillError }}</p>
        </div>

        <!-- 生成结果 -->
        <div v-if="aiFillResults.length > 0" class="space-y-6">
          <h4 class="text-lg font-semibold text-gray-900 dark:text-white">
            生成结果（共 {{ aiFillResults.length }} 个表）
          </h4>
          <div class="text-sm text-gray-500 dark:text-gray-400 mb-4">
            请浏览以下生成结果，确认无误后点击"保存"按钮
          </div>

          <div class="space-y-4 max-h-[400px] overflow-auto">
            <div
              v-for="table in aiFillResults"
              :key="table.table_name"
              class="border border-gray-200 dark:border-gray-700 rounded-lg p-4"
            >
              <h5 class="font-medium text-gray-900 dark:text-white mb-2">
                {{ table.table_name }}
              </h5>
              <div class="ml-4">
                <p class="text-sm text-gray-600 dark:text-gray-400 mb-2">
                  <span class="font-medium">表描述：</span>
                  {{ table.table_description || '(未生成)' }}
                </p>
                <div v-if="table.columns && table.columns.length > 0" class="ml-4 mt-2">
                  <p class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">字段描述：</p>
                  <ul class="space-y-1">
                    <li
                      v-for="col in table.columns"
                      :key="col.column_name"
                      class="text-sm text-gray-600 dark:text-gray-400"
                    >
                      <span class="font-medium">{{ col.column_name }}</span>：
                      {{ col.column_description || '(未生成)' }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 弹窗底部 -->
      <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-3">
        <button
          class="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          @click="showAIFillMetadata = false"
        >
          取消
        </button>
        <button
          v-if="aiFillResults.length > 0"
          class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
          @click="handleSaveMetadataDescriptions"
        >
          保存
        </button>
      </div>
    </div>
  </div>
  
  <!-- 添加示例问题弹窗 -->
  <div v-if="showAddSampleQuestion" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-xl w-11/12 max-w-3xl max-h-[90vh] flex flex-col">
      <!-- 弹窗标题 -->
      <div class="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
          添加示例问题
        </h3>
        <button 
          class="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300"
          @click="showAddSampleQuestion = false"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      </div>
      
      <!-- 表单容器 -->
      <div class="flex-1 overflow-auto p-6">
        <form @submit.prevent="handleSaveSampleQuestion" class="space-y-6">
          <!-- 问题输入 -->
          <div>
            <label for="question" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              问题
            </label>
            <textarea
              id="question"
              v-model="newSampleQuestion.question"
              rows="3"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入示例问题"
              required
            ></textarea>
          </div>
          
          <!-- SQL输入 -->
          <div>
            <label for="question_sql" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              SQL语句
            </label>
            <textarea
              id="question_sql"
              v-model="newSampleQuestion.question_sql"
              rows="4"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono"
              placeholder="请输入SQL语句"
              required
            ></textarea>
          </div>
          
          <!-- 涉及的表 -->
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              涉及的表
            </label>
            <div class="grid grid-cols-2 gap-3">
              <div 
                v-for="table in availableTables" 
                :key="table.id"
                class="flex items-center"
              >
                <input
                  type="checkbox"
                  :id="'table_' + table.id"
                  :value="table.table_name"
                  v-model="newSampleQuestion.selectedTables"
                  class="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                />
                <label :for="'table_' + table.id" class="ml-2 text-sm text-gray-700 dark:text-gray-300">
                  {{ table.table_name }}
                </label>
              </div>
            </div>
          </div>
          
          <!-- 状态选择 -->
          <div>
            <label for="is_active" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              状态
            </label>
            <select
              id="is_active"
              v-model="newSampleQuestion.is_active"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option :value="true">激活</option>
              <option :value="false">未激活</option>
            </select>
          </div>
        </form>
      </div>
      
      <!-- 弹窗底部 -->
      <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-3">
        <button 
          class="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          @click="showAddSampleQuestion = false"
        >
          取消
        </button>
        <button 
          class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          @click="handleSaveSampleQuestion"
        >
          保存
        </button>
      </div>
    </div>
  </div>
  
  <!-- 编辑示例问题弹窗 -->
  <div v-if="showEditSampleQuestion" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-xl w-11/12 max-w-3xl max-h-[90vh] flex flex-col">
      <!-- 弹窗标题 -->
      <div class="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
          编辑示例问题
        </h3>
        <button 
          class="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300"
          @click="showEditSampleQuestion = false"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      </div>
      
      <!-- 表单容器 -->
      <div class="flex-1 overflow-auto p-6">
        <form @submit.prevent="handleSaveEditedSampleQuestion" class="space-y-6">
          <!-- 问题输入 -->
          <div>
            <label for="edit_question" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              问题
            </label>
            <textarea
              id="edit_question"
              v-model="editingSampleQuestion.question"
              rows="3"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入示例问题"
              required
            ></textarea>
          </div>
          
          <!-- SQL输入 -->
          <div>
            <label for="edit_question_sql" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              SQL语句
            </label>
            <textarea
              id="edit_question_sql"
              v-model="editingSampleQuestion.question_sql"
              rows="4"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono"
              placeholder="请输入SQL语句"
              required
            ></textarea>
          </div>
          
          <!-- 涉及的表 -->
          <div>
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              涉及的表
            </label>
            <div class="grid grid-cols-2 gap-3">
              <div 
                v-for="table in availableTables" 
                :key="table.id"
                class="flex items-center"
              >
                <input
                  type="checkbox"
                  :id="'edit_table_' + table.id"
                  :value="table.table_name"
                  v-model="editingSampleQuestion.selectedTables"
                  class="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                />
                <label :for="'edit_table_' + table.id" class="ml-2 text-sm text-gray-700 dark:text-gray-300">
                  {{ table.table_name }}
                </label>
              </div>
            </div>
          </div>
          
          <!-- 状态选择 -->
          <div>
            <label for="edit_is_active" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              状态
            </label>
            <select
              id="edit_is_active"
              v-model="editingSampleQuestion.is_active"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option :value="true">激活</option>
              <option :value="false">未激活</option>
            </select>
          </div>
        </form>
      </div>
      
      <!-- 弹窗底部 -->
      <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-3">
        <button 
          class="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          @click="showEditSampleQuestion = false"
        >
          取消
        </button>
        <button 
          class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          @click="handleSaveEditedSampleQuestion"
        >
          保存
        </button>
      </div>
    </div>
  </div>
  
  <!-- AI生成示例问题弹窗 -->
  <div v-if="showAIGenerateSampleQuestions" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-xl w-11/12 max-w-4xl max-h-[90vh] flex flex-col">
      <!-- 弹窗标题 -->
      <div class="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
          AI生成示例问题
        </h3>
        <button 
          class="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300"
          @click="showAIGenerateSampleQuestions = false"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      </div>
      
      <!-- 生成设置 -->
      <div class="p-6 border-b border-gray-200 dark:border-gray-700">
        <div class="space-y-4">
          <!-- 提示词输入 -->
          <div>
            <label for="ai_prompt" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              提示词（可选）
            </label>
            <textarea
              id="ai_prompt"
              v-model="aiGenerateSettings.prompt"
              rows="3"
              class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="请输入提示词，例如：生成关于销售数据的分析问题"
            ></textarea>
          </div>
          
          <!-- 问题数量设置 -->
          <div>
            <label for="question_count" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              问题数量（{{ aiGenerateSettings.count }}）
            </label>
            <input
                  type="range"
                  id="question_count"
                  v-model.number="aiGenerateSettings.count"
                  min="1"
                  max="50"
                  step="1"
                  class="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer"
                />
                <div class="flex justify-between text-xs text-gray-500 dark:text-gray-400 mt-1">
                  <span>0</span>
                  <span>10</span>
                  <span>20</span>
                  <span>30</span>
                  <span>40</span>
                  <span>50</span>
                </div>
          </div>
          
          <!-- 开始生成按钮 -->
          <div class="flex justify-end">
            <button 
              class="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors flex items-center gap-2"
              @click="handleStartGenerate"
              :disabled="isGenerating"
            >
              <svg v-if="isGenerating" class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <span>{{ isGenerating ? '生成中...' : '开始生成' }}</span>
            </button>
          </div>
        </div>
      </div>
      
      <!-- 生成结果列表 -->
      <div class="flex-1 overflow-auto p-6">
        <div v-if="generatedQuestions.length === 0" class="h-full flex items-center justify-center">
          <div class="text-center">
            <div class="text-6xl text-gray-300 dark:text-gray-600 mb-4">
              <svg class="mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24" width="80" height="80">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
              </svg>
            </div>
            <h3 class="text-xl font-semibold text-gray-900 dark:text-white mb-2">尚未生成示例问题</h3>
            <p class="text-gray-600 dark:text-gray-400">点击"开始生成"按钮使用AI生成示例问题</p>
          </div>
        </div>
        
        <div v-else class="space-y-4">
          <div class="flex items-center justify-between mb-4">
            <h4 class="font-semibold text-gray-900 dark:text-white">生成的示例问题</h4>
            <div class="flex items-center gap-2">
              <button 
                class="text-sm text-primary-600 dark:text-primary-400 hover:underline"
                @click="selectAllGeneratedQuestions"
              >
                {{ allSelected ? '取消全选' : '全选' }}
              </button>
            </div>
          </div>
          
          <div class="space-y-3">
            <div 
              v-for="(question, index) in generatedQuestions" 
              :key="index"
              class="bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-4"
            >
              <div class="flex items-start">
                <input
                  type="checkbox"
                  :id="'generated_question_' + index"
                  :value="question"
                  v-model="selectedGeneratedQuestions"
                  class="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500 mt-1"
                />
                <div class="ml-3 flex-1">
                  <label :for="'generated_question_' + index" class="block text-sm font-medium text-gray-900 dark:text-white">
                    {{ question }}
                  </label>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 弹窗底部 -->
      <div class="p-4 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-3">
        <button 
          class="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
          @click="showAIGenerateSampleQuestions = false"
        >
          退出
        </button>
        <button 
          class="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          @click="handleAddSelectedQuestions"
          :disabled="selectedGeneratedQuestions.length === 0"
        >
          添加选中问题
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chat'
import ChatMessage from '@/components/ChatMessage.vue'
import ChatInput from '@/components/ChatInput.vue'
import QuestionList from '@/components/QuestionList.vue'
import KnowledgeBase from '@/components/KnowledgeBase.vue'
import DataSourceManager from '@/components/DataSourceManager.vue'
import api from '@/services/api'

const chatStore = useChatStore()
const inputText = ref('')
const messagesContainer = ref(null)
const isDark = ref(false)
const isAdminPage = ref(false)
const activeMenu = ref('knowledge-base')
const dataSources = ref([])
const selectedDataSource = ref(null)
const tables = ref([])
const expandedDataSourceId = ref(null)
const selectedTable = ref(null)
const tableStructure = ref(null)
const rootExpanded = ref(true)
// 模型图相关状态
const showSchemaDiagram = ref(false)
const isLoadingSchemaDiagram = ref(false)
const schemaData = ref({ tables: [], relationships: [] })
const schemaDiagramContainer = ref(null)
const draggedElement = ref(null)
const isDragging = ref(false)
const dragOffset = ref({ x: 0, y: 0 })
// AI补填元数据相关状态
const showAIFillMetadata = ref(false)
const aiFillPrompt = ref('')
const aiFillGenerating = ref(false)
const aiFillProgress = ref('')
const aiFillResults = ref([])
const aiFillError = ref('')
// 示例问题相关状态
const sampleQuestions = ref([])
const showAddSampleQuestion = ref(false)
const newSampleQuestion = ref({
  question: '',
  question_sql: '',
  selectedTables: [],
  is_active: true
})
const availableTables = ref([])
// 编辑示例问题相关状态
const showEditSampleQuestion = ref(false)
const editingSampleQuestion = ref({
  id: null,
  question: '',
  question_sql: '',
  selectedTables: [],
  is_active: true
})
// AI生成示例问题相关状态
const showAIGenerateSampleQuestions = ref(false)
const aiGenerateSettings = ref({
  prompt: '',
  count: 10
})
const generatedQuestions = ref([])
const selectedGeneratedQuestions = ref([])
const isGenerating = ref(false)
const allSelected = ref(false)
const showAllSampleQuestions = ref(false)

// 对话界面数据源选择
const selectedDataSourceId = ref('')

// 加载数据源列表（对话界面用）
const loadDataSourceList = async () => {
  try {
    const response = await api.getDataSources()
    if (response.type === 'data_sources') {
      dataSources.value = response.data
      
      // 优先使用上次选中的数据源
      if (selectedDataSourceId.value) {
        const source = dataSources.value.find(s => s.id === parseInt(selectedDataSourceId.value))
        if (source) {
          selectedDataSource.value = source
          return
        }
      }
      
      // 如果没有上次选择，自动选择默认数据源
      const defaultSource = dataSources.value.find(s => s.is_default)
      if (defaultSource) {
        selectedDataSourceId.value = defaultSource.id.toString()
        selectedDataSource.value = defaultSource
        console.log('自动选择默认数据源:', defaultSource.name)
      }
    }
  } catch (error) {
    console.error('Error loading data sources:', error)
  }
}

// 处理数据源选择变化
const handleDataSourceChange = () => {
  if (selectedDataSourceId.value) {
    const source = dataSources.value.find(s => s.id === parseInt(selectedDataSourceId.value))
    selectedDataSource.value = source
    if (source) {
      console.log('已选择数据源:', source.name)
      // 通知后端切换数据源
      chatStore.switchDataSource(source.id)
    }
  } else {
    selectedDataSource.value = null
  }
}

// 加载数据源列表
const loadDataSources = async () => {
  try {
    const response = await api.getDataSources()
    if (response.type === 'data_sources') {
      dataSources.value = response.data
    }
  } catch (error) {
    console.error('Error loading data sources:', error)
  }
}

// 监听菜单切换，当切换到元数据管理时加载数据源
watch(activeMenu, (newMenu) => {
  if (newMenu === 'metadata') {
    loadDataSources()
  } else if (newMenu === 'sample-questions') {
    loadDataSources()
  }
})

// 处理根节点点击事件
const handleRootNodeClick = () => {
  // 点击根节点时重新加载数据源列表
  loadDataSources()
  selectedDataSource.value = null
  tables.value = []
  expandedDataSourceId.value = null
}

// 切换根节点展开/收起状态
const toggleRoot = () => {
  rootExpanded.value = !rootExpanded.value
  if (!rootExpanded.value) {
    // 收起时清空选中的项
    selectedDataSource.value = null
    tables.value = []
    expandedDataSourceId.value = null
  } else {
    // 展开时重新加载数据源
    loadDataSources()
  }
}

// 处理数据源子节点点击事件
const handleDataSourceClick = (source) => {
  // 切换展开/收起状态
  if (expandedDataSourceId.value === source.id) {
    // 当前是展开状态，点击后收起
    expandedDataSourceId.value = null
  } else {
    // 当前是收起状态，点击后展开
    // 先清空库表数据和选中的库表，避免显示上一个数据源的库表
    tables.value = []
    selectedTable.value = null
    tableStructure.value = null
    selectedDataSource.value = source
    loadTables(source.id)
    expandedDataSourceId.value = source.id
  }
}

// 处理库表节点点击事件
const handleTableClick = (table) => {
  selectedTable.value = table
  loadTableStructure(table.id)
}

// 处理示例问题数据源点击事件
const handleSampleQuestionsDataSourceClick = async (source) => {
  selectedDataSource.value = source
  await loadSampleQuestions(source.id)
}

// 加载示例问题列表
const loadSampleQuestions = async (dataSourceId) => {
  try {
    const response = await api.getSampleQuestions(dataSourceId)
    if (response.type === 'sample_questions') {
      sampleQuestions.value = response.data || []
    }
  } catch (error) {
    console.error('加载示例问题失败:', error)
    sampleQuestions.value = []
  }
}

// 处理添加示例问题
const handleAddSampleQuestion = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  // 加载可用的表列表
  try {
    const response = await api.getDataSourceTables(selectedDataSource.value.id)
    if (response.type === 'tables') {
      availableTables.value = response.data || []
    }
  } catch (error) {
    console.error('加载表列表失败:', error)
    availableTables.value = []
  }
  
  // 重置表单
  newSampleQuestion.value = {
    question: '',
    question_sql: '',
    selectedTables: [],
    is_active: true
  }
  
  // 显示弹窗
  showAddSampleQuestion.value = true
}

// 处理保存示例问题
const handleSaveSampleQuestion = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  // 验证表单
  if (!newSampleQuestion.value.question || !newSampleQuestion.value.question_sql) {
    alert('请填写问题和SQL语句')
    return
  }
  
  try {
    // 构建请求数据
    const questionData = {
      data_source_id: selectedDataSource.value.id,
      question: newSampleQuestion.value.question,
      question_sql: newSampleQuestion.value.question_sql,
      table_list: JSON.stringify(newSampleQuestion.value.selectedTables),
      is_active: newSampleQuestion.value.is_active
    }
    
    // 调用API保存示例问题
    const response = await api.addSampleQuestion(questionData)
    if (response.type === 'success') {
      alert('示例问题保存成功')
      
      // 关闭弹窗
      showAddSampleQuestion.value = false
      
      // 重新加载示例问题列表
      await loadSampleQuestions(selectedDataSource.value.id)
    } else {
      alert('保存失败: ' + (response.error || '未知错误'))
    }
  } catch (error) {
    console.error('保存示例问题失败:', error)
    alert('保存失败: ' + error.message)
  }
}

// 处理编辑示例问题按钮点击事件
const handleEditSampleQuestion = (question) => {
  // 加载可用的表列表
  loadAvailableTables()
  
  // 填充编辑表单数据
  editingSampleQuestion.value = {
    id: question.id,
    question: question.question,
    question_sql: question.question_sql || '',
    selectedTables: question.table_list ? JSON.parse(question.table_list) : [],
    is_active: question.is_active
  }
  
  // 显示编辑弹窗
  showEditSampleQuestion.value = true
}

// 加载可用的表列表
const loadAvailableTables = async () => {
  if (!selectedDataSource.value) return
  
  try {
    const response = await api.getDataSourceTables(selectedDataSource.value.id)
    if (response.type === 'tables') {
      availableTables.value = response.data || []
    }
  } catch (error) {
    console.error('加载表列表失败:', error)
    availableTables.value = []
  }
}

// 处理保存编辑后的示例问题
const handleSaveEditedSampleQuestion = async () => {
  if (!editingSampleQuestion.value.question || !editingSampleQuestion.value.question_sql) {
    alert('请填写问题和SQL语句')
    return
  }
  
  try {
    const questionData = {
      question: editingSampleQuestion.value.question,
      question_sql: editingSampleQuestion.value.question_sql,
      table_list: JSON.stringify(editingSampleQuestion.value.selectedTables),
      is_active: editingSampleQuestion.value.is_active
    }
    
    const response = await api.updateSampleQuestion(editingSampleQuestion.value.id, questionData)
    if (response.type === 'success') {
      alert('示例问题更新成功')
      showEditSampleQuestion.value = false
      await loadSampleQuestions(selectedDataSource.value.id)
    } else {
      alert('更新失败: ' + (response.error || '未知错误'))
    }
  } catch (error) {
    console.error('更新示例问题失败:', error)
    alert('更新失败: ' + error.message)
  }
}

// 处理删除示例问题
const handleDeleteSampleQuestion = async (question) => {
  if (!confirm(`确定要删除示例问题"${question.question}"吗？`)) {
    return
  }
  
  try {
    const response = await api.deleteSampleQuestion(question.id)
    if (response.type === 'success') {
      alert('示例问题删除成功')
      await loadSampleQuestions(selectedDataSource.value.id)
    } else {
      alert('删除失败: ' + (response.error || '未知错误'))
    }
  } catch (error) {
    console.error('删除示例问题失败:', error)
    alert('删除失败: ' + error.message)
  }
}

// 处理AI生成示例问题按钮点击事件
const handleAIGenerateSampleQuestions = () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  // 重置状态
  aiGenerateSettings.value = {
    prompt: '',
    count: 10
  }
  generatedQuestions.value = []
  selectedGeneratedQuestions.value = []
  isGenerating.value = false
  allSelected.value = false
  
  // 显示弹窗
  showAIGenerateSampleQuestions.value = true
}

// 处理开始生成按钮点击事件
const handleStartGenerate = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  try {
    isGenerating.value = true
    
    // 调用API生成示例问题
    const response = await api.generateSampleQuestions({
      data_source_id: selectedDataSource.value.id,
      prompt: aiGenerateSettings.value.prompt,
      count: aiGenerateSettings.value.count
    })
    
    if (response.type === 'success') {
      generatedQuestions.value = response.questions || []
      selectedGeneratedQuestions.value = []
      allSelected.value = false
    } else {
      alert('生成失败: ' + (response.error || '未知错误'))
    }
  } catch (error) {
    console.error('生成示例问题失败:', error)
    alert('生成失败: ' + error.message)
  } finally {
    isGenerating.value = false
  }
}

// 处理全选/取消全选
const selectAllGeneratedQuestions = () => {
  if (allSelected.value) {
    // 取消全选
    selectedGeneratedQuestions.value = []
  } else {
    // 全选
    selectedGeneratedQuestions.value = [...generatedQuestions.value]
  }
  allSelected.value = !allSelected.value
}

// 处理添加选中问题
const handleAddSelectedQuestions = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  if (selectedGeneratedQuestions.value.length === 0) {
    alert('请选择至少一个问题')
    return
  }
  
  try {
    // 批量添加选中的问题
    for (const questionText of selectedGeneratedQuestions.value) {
      const questionData = {
        data_source_id: selectedDataSource.value.id,
        question: questionText,
        question_sql: '', // AI生成的问题暂时没有SQL语句
        table_list: JSON.stringify([]), // 暂时为空，后续可以根据问题内容自动分析
        is_active: true
      }
      
      await api.addSampleQuestion(questionData)
    }
    
    alert(`成功添加 ${selectedGeneratedQuestions.value.length} 个示例问题`)
    
    // 关闭弹窗
    showAIGenerateSampleQuestions.value = false
    
    // 重新加载示例问题列表
    await loadSampleQuestions(selectedDataSource.value.id)
  } catch (error) {
    console.error('添加选中问题失败:', error)
    alert('添加失败: ' + error.message)
  }
}

// 处理更新元数据
const handleRefreshMetadata = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }

  try {
    const response = await api.refreshMetadata(selectedDataSource.value.id)
    if (response.type === 'success') {
      alert(response.message)
      // 重新加载库表列表
      await loadTables(selectedDataSource.value.id)
    } else {
      alert('更新元数据失败：' + response.error)
    }
  } catch (error) {
    console.error('Error refreshing metadata:', error)
    alert('更新元数据失败：' + error.message)
  }
}

// 处理AI补填元数据 - 生成描述
const handleGenerateMetadataDescriptions = async () => {
  if (!selectedDataSource.value) {
    aiFillError.value = '请先选择一个数据源'
    return
  }

  aiFillGenerating.value = true
  aiFillProgress.value = '正在获取元数据信息...'
  aiFillError.value = ''
  aiFillResults.value = []

  try {
    aiFillProgress.value = '正在调用AI生成描述...'
    const response = await api.generateMetadataDescriptions(
      selectedDataSource.value.id,
      aiFillPrompt.value
    )

    if (response.type === 'generated_descriptions') {
      aiFillResults.value = response.data.tables || []
      aiFillProgress.value = '生成完成！'
    } else {
      aiFillError.value = response.error || '生成失败'
      aiFillProgress.value = ''
    }
  } catch (error) {
    console.error('Error generating metadata descriptions:', error)
    aiFillError.value = error.message || '生成失败'
    aiFillProgress.value = ''
  } finally {
    aiFillGenerating.value = false
  }
}

// 处理AI补填元数据 - 保存描述
const handleSaveMetadataDescriptions = async () => {
  if (!selectedDataSource.value || aiFillResults.value.length === 0) {
    alert('没有可保存的描述信息')
    return
  }

  try {
    const response = await api.saveMetadataDescriptions(
      selectedDataSource.value.id,
      aiFillResults.value
    )

    if (response.type === 'success') {
      alert(response.message)
      showAIFillMetadata.value = false
      // 重置状态
      aiFillPrompt.value = ''
      aiFillResults.value = []
      aiFillProgress.value = ''
      aiFillError.value = ''
      // 重新加载库表列表
      await loadTables(selectedDataSource.value.id)
    } else {
      alert('保存失败：' + response.error)
    }
  } catch (error) {
    console.error('Error saving metadata descriptions:', error)
    alert('保存失败：' + error.message)
  }
}

// 打开模型图弹窗
const openSchemaDiagram = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  // 首先立即显示模型图界面，不显示加载动画，让用户看到增量加载过程
  showSchemaDiagram.value = true
  isLoadingSchemaDiagram.value = false // 直接设置为 false，让模型图内容显示
  
  try {
    // 生成模型图
    await loadSchemaData(selectedDataSource.value.id)
  } catch (error) {
    console.error('加载模型图数据失败:', error)
    alert('加载模型图数据失败: ' + error.message)
  }
}

// 刷新模型图
const refreshSchemaDiagram = async () => {
  if (!selectedDataSource.value) {
    alert('请先选择一个数据源')
    return
  }
  
  // 不显示加载动画，让用户看到增量加载过程
  isLoadingSchemaDiagram.value = false
  
  try {
    // 重新加载模型图数据
    await loadSchemaData(selectedDataSource.value.id)
  } catch (error) {
    console.error('刷新模型图失败:', error)
    alert('刷新模型图失败: ' + error.message)
  }
}

// 加载模型图数据
const loadSchemaData = async (dataSourceId) => {
  try {
    const response = await api.getDataSourceTables(dataSourceId)
    
    if (response.type === 'tables') {
      const tablesData = response.data || []
      
      // 提取表和字段信息
      const tables = tablesData.map((table, index) => ({
        id: table.id,
        name: table.table_name,
        columns: [], // 初始为空，后续增量加载
        // 计算位置信息
        position: {
          left: (index * 250) % 800,
          top: Math.floor(index / 3) * 200
        }
      }))
      
      // 先显示所有表（无字段），让用户看到进度
      schemaData.value = { tables: tables, relationships: [] }
      
      // 增量加载每个表的字段信息，每加载完一个就更新显示
      for (const table of tables) {
        try {
          const structureResponse = await api.getTableStructure(table.id)
          if (structureResponse.type === 'table_structure') {
            table.columns = structureResponse.data?.columns || []
            
            // 更新关系线
            updateRelationships()
            
            // 每加载完一个表就更新显示，让用户看到进度
            schemaData.value = { 
              tables: [...schemaData.value.tables], 
              relationships: [...schemaData.value.relationships] 
            }
          }
        } catch (tableError) {
          console.error('获取表结构失败:', tableError)
        }
        
        // 使用 Vue 的 nextTick 确保 DOM 更新
        await new Promise(resolve => setTimeout(resolve, 50))
      }

      // 不再保存模型图到数据库
    } else {
      console.error('获取表列表失败，响应类型:', response.type)
    }
  } catch (error) {
    console.error('加载模型图数据失败:', error)
    throw error
  }
}

// 更新关系线
const updateRelationships = () => {
  const relationships = []
  schemaData.value.tables.forEach((table) => {
    table.columns.forEach((column) => {
      if (column.is_foreign_key && column.foreign_table) {
        const targetTable = schemaData.value.tables.find(t => t.name === column.foreign_table)
        if (targetTable) {
          const sourceLeft = table.position.left
          const sourceTop = table.position.top
          const targetLeft = targetTable.position.left
          const targetTop = targetTable.position.top
          
          const sourceX = sourceLeft + 220
          const sourceY = sourceTop + 30
          const targetX = targetLeft
          const targetY = targetTop + 30
          
          const path = `M ${sourceX} ${sourceY} L ${targetX} ${targetY}`
          
          relationships.push({
            id: `${table.id}_${targetTable.id}_${column.name}`,
            source: table.id,
            target: targetTable.id,
            sourceColumn: column.name,
            targetColumn: column.foreign_column,
            path: path
          })
        }
      }
    })
  })
  schemaData.value.relationships = relationships
}

// 生成 drawio 格式的 XML - ERWIN/PowerDesigner 物理模型样式
const generateDrawioXml = (schemaData) => {
  let xml = '<?xml version="1.0" encoding="UTF-8"?>'
  xml += '<mxfile host="app.diagrams.net">'
  xml += '<diagram name="数据模型图" id="schema-diagram">'
  xml += '<mxGraphModel dx="1200" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="1200">'
  xml += '<root>'
  xml += '<mxCell id="0"/>'
  xml += '<mxCell id="1" parent="0"/>'

  // 添加表节点 - ERWIN/PowerDesigner 物理模型样式
  schemaData.tables.forEach((table, index) => {
    const cellId = index + 2
    const left = table.position?.left || (index * 260 % 900)
    const top = table.position?.top || Math.floor(index / 3) * 220

    // 计算表高度：表头40 + 列数*24 + 额外空间
    const tableHeight = 50 + table.columns.length * 22 + 10

    // 表头样式 - ERWIN 风格蓝色表头
    const headerStyle = 'swimlane;html=1;fontSize=12;fontStyle=1;align=center;verticalAlign=top;fontColor=#FFFFFF;fillColor=#2E75B6;strokeColor=#1F4E79;spacing=10;'
    xml += `<mxCell id="${cellId}" value="${table.name}" style="${headerStyle}" vertex="1" parent="1">`
    xml += `<mxGeometry x="${left}" y="${top}" width="240" height="${tableHeight}" as="geometry"/>`
    xml += '</mxCell>'

    // 列头行样式
    const colHeaderStyle = 'html=1;whiteSpace=wrap;fontSize=10;fontStyle=1;align=center;verticalAlign=middle;fontColor=#000000;fillColor=#D6DCE5;strokeColor=#808080;spacingLeft=4;spacingRight=4;'
    xml += `<mxCell id="${cellId}_colheader" value="<b>#</b>&#9;字段名&#9;&#9;&#9;&#9;&#9;&#9;&#9;类型&#9;&#9;PK&#9;FK&#9;NN" style="${colHeaderStyle}" vertex="1" parent="${cellId}">`
    xml += `<mxGeometry y="26" width="240" height="24" as="geometry"/>`
    xml += '</mxCell>'

    // 添加列信息
    table.columns.forEach((col, colIndex) => {
      const colCellId = cellId * 100 + colIndex
      const yPos = 50 + colIndex * 22

      // 构建列值
      let colValue = `<b>${colIndex + 1}</b>&#9;${col.name}&#9;&#9;&#9;&#9;&#9;&#9;&#9;${col.type}&#9;&#9;`

      // PK 标记
      colValue += col.key === 'PRI' ? '<b>✓</b>' : '-'
      colValue += '&#9;'

      // FK 标记
      colValue += col.is_foreign_key ? '<b>✓</b>' : '-'
      colValue += '&#9;'

      // NN (Not Null) 标记
      colValue += !col.nullable ? '<b>✓</b>' : '-'

      // 根据列类型设置样式
      let bgColor = '#FFFFFF'
      let fontStyle = 'fontSize=10;align=left;verticalAlign=middle;fontColor=#000000;spacingLeft=4;spacingRight=4;'

      if (col.key === 'PRI') {
        // 主键列 - 黄色背景
        bgColor = '#FFF2CC'
        fontStyle = 'fontSize=10;fontStyle=1;align=left;verticalAlign=middle;fontColor=#000000;spacingLeft=4;spacingRight=4;'
      } else if (col.is_foreign_key) {
        // 外键列 - 浅绿色背景
        bgColor = '#E2EFDA'
        fontStyle = 'fontSize=10;align=left;verticalAlign=middle;fontColor=#000000;spacingLeft=4;spacingRight=4;'
      }

      const colStyle = `html=1;whiteSpace=wrap;${fontStyle}fillColor=${bgColor};strokeColor=#808080;`
      xml += `<mxCell id="${colCellId}" value="${colValue}" style="${colStyle}" vertex="1" parent="${cellId}">`
      xml += `<mxGeometry y="${yPos}" width="240" height="22" as="geometry"/>`
      xml += '</mxCell>'
    })
  })

  // 添加外键关系线
  let edgeId = 10000
  schemaData.tables.forEach((table, tableIndex) => {
    table.columns.forEach((col) => {
      if (col.is_foreign_key && col.foreign_table) {
        // 找到被引用的表
        const targetTable = schemaData.tables.find(t => t.name === col.foreign_table)
        if (targetTable) {
          const sourceCellId = tableIndex + 2
          const targetCellId = schemaData.tables.indexOf(targetTable) + 2

          // 添加关系线
          const edgeStyle = 'html=1;strokeColor=#0070C0;strokeWidth=1;endArrow=ERoneToMany;endFill=1;exitX=1;exitY=0.5;exitPerimeter=0;entryX=0;entryY=0.5;entryPerimeter=0;'
          xml += `<mxCell id="${edgeId}" style="${edgeStyle}" edge="1" parent="1" source="${sourceCellId}" target="${targetCellId}">`
          xml += `<mxGeometry relative="1" as="geometry"/>`
          xml += '</mxCell>'
          edgeId++
        }
      }
    })
  })

  xml += '</root>'
  xml += '</mxGraphModel>'
  xml += '</diagram>'
  xml += '</mxfile>'

  return xml
}

// 拖拽相关方法
const onDragStart = (event, tableId) => {
  draggedElement.value = tableId
  event.dataTransfer.effectAllowed = 'move'
}

const onDrop = (event, tableId) => {
  event.preventDefault()
  if (draggedElement.value !== tableId) {
    // 在这里可以实现表节点的位置交换逻辑
    // 目前只是简单的拖拽效果
  }
  draggedElement.value = null
}

// 鼠标按下事件 - 开始拖拽
const onMouseDown = (event, tableId) => {
  isDragging.value = true
  draggedElement.value = tableId
  
  // 计算鼠标相对于表元素的偏移
  const tableElement = event.currentTarget
  const rect = tableElement.getBoundingClientRect()
  
  dragOffset.value = {
    x: event.clientX - rect.left,
    y: event.clientY - rect.top
  }
  
  // 添加鼠标移动和释放事件监听
  document.addEventListener('mousemove', onMouseMove)
  document.addEventListener('mouseup', onMouseUp)
  document.addEventListener('mouseleave', onMouseUp)
  
  event.preventDefault()
}

// 鼠标移动事件 - 拖动表
const onMouseMove = (event) => {
  if (!isDragging.value || !draggedElement.value) return
  
  // 检查鼠标按钮状态，确保只有左键按下时才继续拖拽
  if (event.buttons !== 1) {
    onMouseUp()
    return
  }
  
  const table = schemaData.value.tables.find(t => t.id === draggedElement.value)
  if (!table) return
  
  const containerElement = schemaDiagramContainer.value
  if (!containerElement) {
    console.error('容器元素未找到')
    return
  }
  
  const containerRect = containerElement.getBoundingClientRect()
  
  // 计算新位置
  let newLeft = event.clientX - containerRect.left - dragOffset.value.x
  let newTop = event.clientY - containerRect.top - dragOffset.value.y
  
  // 直接更新表的位置，暂时移除边界检查
  table.position = {
    left: newLeft,
    top: newTop
  }
}

// 鼠标释放事件 - 结束拖拽
const onMouseUp = () => {
  // 立即重置拖拽状态
  isDragging.value = false
  draggedElement.value = null
  
  // 立即移除事件监听
  document.removeEventListener('mousemove', onMouseMove)
  document.removeEventListener('mouseup', onMouseUp)
  document.removeEventListener('mouseleave', onMouseUp)
  
  // 不再保存位置到数据库
}

// 加载库表结构
const loadTableStructure = async (tableId) => {
  try {
    // 调用 API 获取库表结构
    const response = await api.getTableStructure(tableId)
    if (response.type === 'table_structure') {
      tableStructure.value = response.data
    } else {
      console.error('Failed to load table structure:', response)
      tableStructure.value = null
    }
  } catch (error) {
    console.error('Error loading table structure:', error)
    tableStructure.value = null
  }
}

// 加载数据源的库表列表
const loadTables = async (dataSourceId) => {
  try {
    // 调用API获取库表列表
    const response = await api.getDataSourceTables(dataSourceId)
    if (response.type === 'tables') {
      tables.value = response.data
    }
  } catch (error) {
    console.error('Error loading tables:', error)
    tables.value = []
  }
}

// Initialize theme
onMounted(() => {
  // Check system preference
  if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    isDark.value = true
    document.documentElement.classList.add('dark')
  }
  
  // Load initial data
  chatStore.loadSampleQuestions()
  chatStore.loadQuestionHistory()
  
  // Load data sources for selection
  loadDataSourceList()
})

// Watch messages and scroll to bottom
watch(() => chatStore.messages.length, () => {
  nextTick(() => {
    scrollToBottom()
  })
})

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

function handleSend(text) {
  chatStore.askQuestion(text)
  inputText.value = ''
}

function handleQuestionSelect(question) {
  inputText.value = question
  handleSend(question)
}

function toggleTheme() {
  isDark.value = !isDark.value
  if (isDark.value) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
}

function formatTime(timestamp) {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<style>
.app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
