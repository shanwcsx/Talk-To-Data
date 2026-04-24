<template>
  <div class="space-y-6">
    <!-- 默认数据源提示 -->
    <div class="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg px-4 py-3">
      <div class="flex items-start">
        <svg class="w-5 h-5 text-blue-400 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
        </svg>
        <div class="ml-3">
          <p class="text-sm text-blue-800 dark:text-blue-200">
            默认数据源是系统优先使用的数据源，在对话界面中会优先选择默认数据源进行查询。
          </p>
        </div>
      </div>
    </div>
    
    <!-- 数据源列表 -->
    <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
      <div class="px-6 py-4 border-b border-gray-200 dark:border-gray-700 flex justify-between items-center">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white">数据源列表</h3>
        <div class="flex gap-2">
          <button 
            @click="showBatchCreateModal = true"
            class="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors flex items-center gap-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path>
            </svg>
            批量创建
          </button>
          <button 
            @click="showAddModal = true"
            class="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors flex items-center gap-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path>
            </svg>
            添加数据源
          </button>
        </div>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50 dark:bg-gray-700">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                名称
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                类型
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                连接信息
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                状态
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
                操作
              </th>
            </tr>
          </thead>
          <tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
            <tr v-for="source in dataSources" :key="source.id">
              <td class="px-6 py-4 whitespace-nowrap max-w-xs">
                <div class="flex items-center gap-2">
                  <div class="text-sm font-medium text-gray-900 dark:text-white truncate" :title="source.name">
                    {{ source.name }}
                    <span v-if="source.is_default" class="ml-2 px-2 py-0.5 text-xs bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200 rounded">
                      默认
                    </span>
                  </div>
                </div>
                <div v-if="source.description" class="text-sm text-gray-500 dark:text-gray-400 truncate" :title="source.description">{{ source.description }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full" :class="source.type === 'mysql' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200' : 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'">
                  {{ source.type.toUpperCase() }}
                </span>
              </td>
              <td class="px-6 py-4 max-w-xs">
                <div class="text-sm text-gray-900 dark:text-white truncate" :title="source.type === 'mysql' ? `${source.mysql_host}:${source.mysql_port}/${source.mysql_database}` : source.sqlite_path">
                  <template v-if="source.type === 'mysql'">
                    {{ source.mysql_host }}:{{ source.mysql_port }}/{{ source.mysql_database }}
                  </template>
                  <template v-else>
                    {{ source.sqlite_path }}
                  </template>
                </div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full" :class="source.status === 'active' ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200' : 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300'">
                  {{ source.status }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button 
                  @click="editDataSource(source)"
                  class="text-primary-600 hover:text-primary-900 dark:text-primary-400 dark:hover:text-primary-300 mr-3"
                >
                  编辑
                </button>
                <button 
                  @click="deleteDataSource(source)"
                  class="text-red-600 hover:text-red-900 dark:text-red-400 dark:hover:text-red-300"
                  :disabled="source.is_default"
                  :title="source.is_default ? '不能删除默认数据源' : ''"
                >
                  删除
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="dataSources.length === 0" class="px-6 py-12 text-center">
        <div class="text-gray-400">暂无数据源</div>
      </div>
    </div>

    <!-- 添加/编辑数据源模态框 -->
    <div v-if="showAddModal || showEditModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white dark:bg-gray-800 rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-hidden flex flex-col">
        <!-- 模态框头部 -->
        <div class="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
            {{ showEditModal ? '编辑数据源' : '添加数据源' }}
          </h3>
          <button
            @click="closeModal"
            class="p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
          </button>
        </div>
        
        <!-- 模态框内容 -->
        <div class="flex-1 overflow-y-auto p-6">
          <form @submit.prevent="saveDataSource" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                数据源名称 *
              </label>
              <input 
                v-model="formData.name" 
                type="text" 
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                required
              >
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                数据源类型 *
              </label>
              <select 
                v-model="formData.type" 
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                required
              >
                <option value="mysql">MySQL</option>
                <option value="sqlite">SQLite</option>
              </select>
            </div>

            <!-- MySQL 特定字段 -->
            <div v-if="formData.type === 'mysql'" class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  主机地址 *
                </label>
                <input 
                  v-model="formData.mysql_host" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  端口
                </label>
                <input 
                  v-model="formData.mysql_port" 
                  type="number" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  数据库名称 *
                </label>
                <input 
                  v-model="formData.mysql_database" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  用户名 *
                </label>
                <input 
                  v-model="formData.mysql_username" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  密码
                </label>
                <input 
                  v-model="formData.mysql_password" 
                  type="password" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                >
              </div>
            </div>

            <!-- SQLite 特定字段 -->
            <div v-else-if="formData.type === 'sqlite'">
              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  数据库文件路径 *
                </label>
                <input 
                  v-model="formData.sqlite_path" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                描述
              </label>
              <textarea 
                v-model="formData.description" 
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                rows="3"
              ></textarea>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                状态
              </label>
              <select 
                v-model="formData.status" 
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
              >
                <option value="active">活跃</option>
                <option value="inactive">非活跃</option>
              </select>
            </div>

            <div>
              <label class="flex items-center space-x-2">
                <input 
                  v-model="formData.is_default" 
                  type="checkbox" 
                  class="w-4 h-4 text-primary-600 bg-gray-100 border-gray-300 rounded focus:ring-primary-500 dark:focus:ring-primary-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                >
                <span class="text-sm font-medium text-gray-700 dark:text-gray-300">设为默认数据源</span>
              </label>
              <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">
                默认数据源只能有一个，设置后其他数据源将自动取消默认状态
              </p>
            </div>

            <div class="pt-4">
              <button 
                @click="testConnection"
                type="button"
                class="px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-colors mr-2"
              >
                测试连接
              </button>
              <button 
                type="submit"
                class="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
              >
                {{ showEditModal ? '保存修改' : '添加数据源' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- 确认删除模态框 -->
    <div v-if="showDeleteModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white dark:bg-gray-800 rounded-xl shadow-xl max-w-md w-full">
        <div class="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white">确认删除</h3>
        </div>
        <div class="px-6 py-4">
          <p class="text-gray-700 dark:text-gray-300">
            确定要删除数据源 "{{ deleteSource?.name }}" 吗？此操作无法撤销。
          </p>
        </div>
        <div class="px-6 py-4 border-t border-gray-200 dark:border-gray-700 flex justify-end gap-2">
          <button 
            @click="showDeleteModal = false"
            class="px-4 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 dark:bg-gray-700 dark:hover:bg-gray-600 dark:text-gray-200 rounded-lg transition-colors"
          >
            取消
          </button>
          <button 
            @click="confirmDelete"
            class="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors"
          >
            删除
          </button>
        </div>
      </div>
    </div>

    <!-- 批量创建数据源模态框 -->
    <div v-if="showBatchCreateModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white dark:bg-gray-800 rounded-xl shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden flex flex-col">
        <!-- 模态框头部 -->
        <div class="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white">
            批量创建数据源
          </h3>
          <button
            @click="closeBatchCreateModal"
            class="p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
          </button>
        </div>
        
        <!-- 模态框内容 -->
        <div class="flex-1 overflow-y-auto p-6">
          <div class="space-y-4">
            <!-- 数据源类型选择 -->
            <div>
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                数据源类型 *
              </label>
              <select 
                v-model="batchFormData.type" 
                class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                required
                @change="resetBatchForm"
              >
                <option value="mysql">MySQL</option>
                <option value="sqlite">SQLite</option>
              </select>
            </div>

            <!-- MySQL 特定字段 -->
            <div v-if="batchFormData.type === 'mysql'" class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  主机地址 *
                </label>
                <input 
                  v-model="batchFormData.mysql_host" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  端口
                </label>
                <input 
                  v-model="batchFormData.mysql_port" 
                  type="number" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  用户名 *
                </label>
                <input 
                  v-model="batchFormData.mysql_username" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  required
                >
              </div>

              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  密码
                </label>
                <input 
                  v-model="batchFormData.mysql_password" 
                  type="password" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                >
              </div>

              <!-- 数据库列表 -->
              <div>
                <div class="flex justify-between items-center mb-2">
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
                    可选数据库
                  </label>
                  <button 
                    @click="loadMySQLDatabases"
                    type="button"
                    class="px-3 py-1 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors text-sm"
                    :disabled="!batchFormData.mysql_host || !batchFormData.mysql_username"
                  >
                    加载数据库
                  </button>
                </div>
                <div v-if="loadingDatabases" class="text-center py-4">
                  <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
                  <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">加载中...</p>
                </div>
                <div v-else-if="mysqlDatabases.length > 0" class="border border-gray-200 dark:border-gray-700 rounded-lg max-h-60 overflow-y-auto">
                  <div 
                    v-for="db in mysqlDatabases" 
                    :key="db"
                    class="flex items-center p-3 border-b border-gray-100 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700"
                  >
                    <input 
                      type="checkbox" 
                      :id="`db-${db}`"
                      :value="db"
                      v-model="selectedMySQLDatabases"
                      class="w-4 h-4 text-primary-600 bg-gray-100 border-gray-300 rounded focus:ring-primary-500 dark:focus:ring-primary-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                    >
                    <label :for="`db-${db}`" class="ml-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
                      {{ db }}
                    </label>
                  </div>
                </div>
                <div v-else class="text-center py-4 text-gray-500 dark:text-gray-400 text-sm">
                  暂无数据库，请点击"加载数据库"按钮
                </div>
              </div>
            </div>

            <!-- SQLite 特定字段 -->
            <div v-else-if="batchFormData.type === 'sqlite'" class="space-y-4">
              <div>
                <div class="flex justify-between items-center mb-2">
                  <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    SQLite文件目录 *
                  </label>
                  <button 
                    @click="loadSQLiteFiles"
                    type="button"
                    class="px-3 py-1 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors text-sm"
                    :disabled="!batchFormData.sqlite_dir"
                  >
                    加载文件
                  </button>
                </div>
                <input 
                  v-model="batchFormData.sqlite_dir" 
                  type="text" 
                  class="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-700 dark:text-white"
                  placeholder="例如: C:\\path\\to\\sqlite\\files"
                  required
                >
              </div>

              <!-- SQLite文件列表 -->
              <div>
                <label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  可选SQLite文件
                </label>
                <div v-if="loadingSQLiteFiles" class="text-center py-4">
                  <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
                  <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">加载中...</p>
                </div>
                <div v-else-if="sqliteFiles.length > 0" class="border border-gray-200 dark:border-gray-700 rounded-lg max-h-60 overflow-y-auto">
                  <div 
                    v-for="file in sqliteFiles" 
                    :key="file.path"
                    class="flex items-center p-3 border-b border-gray-100 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700"
                  >
                    <input 
                      type="checkbox" 
                      :id="`file-${file.path}`"
                      :value="file.path"
                      v-model="selectedSQLiteFiles"
                      class="w-4 h-4 text-primary-600 bg-gray-100 border-gray-300 rounded focus:ring-primary-500 dark:focus:ring-primary-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                    >
                    <label :for="`file-${file.path}`" class="ml-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
                      {{ file.name }}
                    </label>
                  </div>
                </div>
                <div v-else class="text-center py-4 text-gray-500 dark:text-gray-400 text-sm">
                  暂无SQLite文件，请点击"加载文件"按钮
                </div>
              </div>
            </div>

            <div class="pt-4">
              <!-- 批量创建进度信息 -->
              <div v-if="batchCreating" class="mb-4 p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
                <div class="flex items-center justify-between mb-2">
                  <span class="text-sm font-medium text-gray-700 dark:text-gray-300">批量创建进度</span>
                  <span class="text-sm text-gray-500 dark:text-gray-400">{{ batchCreateProgress.completed }}/{{ batchCreateProgress.total }}</span>
                </div>
                <div class="w-full bg-gray-200 dark:bg-gray-600 rounded-full h-2.5 mb-2">
                  <div 
                    class="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                    :style="{ width: `${batchCreateProgress.total > 0 ? (batchCreateProgress.completed / batchCreateProgress.total) * 100 : 0}%` }"
                  ></div>
                </div>
                <p class="text-sm text-gray-600 dark:text-gray-400" v-if="batchCreateProgress.current">
                  当前创建: {{ batchCreateProgress.current }}
                </p>
              </div>
              
              <button 
                @click="batchCreateDataSources"
                type="button"
                class="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
                :disabled="batchCreating || (batchFormData.type === 'mysql' && selectedMySQLDatabases.length === 0) || (batchFormData.type === 'sqlite' && selectedSQLiteFiles.length === 0)"
              >
                <span v-if="batchCreating" class="flex items-center gap-2">
                  <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  创建中...
                </span>
                <span v-else>批量创建数据源</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 通知消息 -->
    <div v-if="notification" class="fixed bottom-4 right-4 z-50 max-w-md" :class="notification.type === 'success' ? 'bg-green-500' : 'bg-red-500'">
      <div class="p-4 rounded-lg shadow-lg text-white max-h-48 overflow-y-auto">
        <div class="flex gap-2">
          <svg v-if="notification.type === 'success'" class="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
          </svg>
          <svg v-else class="w-5 h-5 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-.77-2.694-.77-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
          </svg>
          <span class="flex-1 whitespace-pre-wrap break-words">{{ notification.message }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'

// 响应式数据
const dataSources = ref([])
const showAddModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const showBatchCreateModal = ref(false)
const formData = ref({})
const batchFormData = ref({
  type: 'mysql',
  mysql_port: 3306,
  mysql_host: '',
  mysql_username: '',
  mysql_password: '',
  sqlite_dir: ''
})
const deleteSource = ref(null)
const notification = ref(null)

// 批量创建相关数据
const mysqlDatabases = ref([])
const sqliteFiles = ref([])
const selectedMySQLDatabases = ref([])
const selectedSQLiteFiles = ref([])
const loadingDatabases = ref(false)
const loadingSQLiteFiles = ref(false)
const batchCreating = ref(false)
const batchCreateProgress = ref({
  total: 0,
  completed: 0,
  current: ''
})

// 加载数据源列表
const loadDataSources = async () => {
  try {
    const response = await api.getDataSources()
    if (response.type === 'data_sources') {
      dataSources.value = response.data
    }
  } catch (error) {
    showNotification('error', '加载数据源失败')
    console.error('Error loading data sources:', error)
  }
}

// 打开添加模态框
const openAddModal = () => {
  formData.value = {
    name: '',
    type: 'mysql',
    mysql_port: 3306,
    status: 'active',
    is_default: false
  }
  showAddModal.value = true
  showEditModal.value = false
}

// 打开编辑模态框
const editDataSource = (source) => {
  formData.value = { 
    ...source,
    is_default: source.is_default === 1 || source.is_default === true
  }
  showEditModal.value = true
  showAddModal.value = false
}

// 关闭模态框
const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  showDeleteModal.value = false
  formData.value = {}
  deleteSource.value = null
}

// 保存数据源
const saveDataSource = async () => {
  try {
    let response
    if (showEditModal.value) {
      response = await api.updateDataSource(formData.value.id, formData.value)
    } else {
      response = await api.addDataSource(formData.value)
    }
    
    if (response.type === 'success') {
      showNotification('success', showEditModal.value ? '数据源更新成功' : '数据源添加成功')
      closeModal()
      loadDataSources()
    }
  } catch (error) {
    showNotification('error', '保存数据源失败')
    console.error('Error saving data source:', error)
  }
}

// 测试连接
const testConnection = async () => {
  try {
    // 构建连接参数信息
    let connectionInfo = ''
    if (formData.value.type === 'mysql') {
      connectionInfo = `主机: ${formData.value.mysql_host}\n端口: ${formData.value.mysql_port}\n数据库: ${formData.value.mysql_database}\n用户名: ${formData.value.mysql_username}\n密码: ${formData.value.mysql_password}`
    } else if (formData.value.type === 'sqlite') {
      connectionInfo = `文件路径: ${formData.value.sqlite_path}`
    }
    
    // 显示连接参数
    console.log('测试连接参数:', connectionInfo)
    
    const response = await api.testDataSource(formData.value)
    if (response.type === 'success') {
      showNotification('success', `连接测试成功\n${connectionInfo}`)
    } else {
      showNotification('error', `${response.error || '连接测试失败'}\n${connectionInfo}`)
    }
  } catch (error) {
    showNotification('error', '连接测试失败')
    console.error('Error testing connection:', error)
  }
}

// 打开删除确认模态框
const deleteDataSource = (source) => {
  deleteSource.value = source
  showDeleteModal.value = true
}

// 确认删除
const confirmDelete = async () => {
  if (!deleteSource.value) return
  
  try {
    const response = await api.deleteDataSource(deleteSource.value.id)
    if (response.type === 'success') {
      showNotification('success', '数据源删除成功')
      closeModal()
      loadDataSources()
    }
  } catch (error) {
    showNotification('error', '删除数据源失败')
    console.error('Error deleting data source:', error)
  }
}

// 显示通知
const showNotification = (type, message) => {
  notification.value = { type, message }
  setTimeout(() => {
    notification.value = null
  }, 3000)
}

// 批量创建相关方法
const closeBatchCreateModal = () => {
  showBatchCreateModal.value = false
  resetBatchForm()
}

const resetBatchForm = () => {
  batchFormData.value = {
    type: batchFormData.value.type,
    mysql_port: 3306,
    mysql_host: '',
    mysql_username: '',
    mysql_password: '',
    sqlite_dir: ''
  }
  mysqlDatabases.value = []
  sqliteFiles.value = []
  selectedMySQLDatabases.value = []
  selectedSQLiteFiles.value = []
  loadingDatabases.value = false
  loadingSQLiteFiles.value = false
  batchCreating.value = false
  batchCreateProgress.value = {
    total: 0,
    completed: 0,
    current: ''
  }
}

const loadMySQLDatabases = async () => {
  try {
    loadingDatabases.value = true
    const response = await api.getMySQLDatabases({
      mysql_host: batchFormData.value.mysql_host,
      mysql_port: batchFormData.value.mysql_port,
      mysql_username: batchFormData.value.mysql_username,
      mysql_password: batchFormData.value.mysql_password
    })
    if (response.type === 'success') {
      mysqlDatabases.value = response.databases
    } else {
      showNotification('error', response.error || '加载数据库失败')
    }
  } catch (error) {
    showNotification('error', '加载数据库失败')
    console.error('Error loading MySQL databases:', error)
  } finally {
    loadingDatabases.value = false
  }
}

const loadSQLiteFiles = async () => {
  try {
    loadingSQLiteFiles.value = true
    const response = await api.getSQLiteFiles(batchFormData.value.sqlite_dir)
    if (response.type === 'success') {
      // 将文件路径转换为对象格式，包含path和name属性
      sqliteFiles.value = response.files.map(filePath => ({
        path: filePath,
        name: filePath.split('\\').pop()
      }))
    } else {
      showNotification('error', response.error || '加载SQLite文件失败')
    }
  } catch (error) {
    showNotification('error', '加载SQLite文件失败')
    console.error('Error loading SQLite files:', error)
  } finally {
    loadingSQLiteFiles.value = false
  }
}

const batchCreateDataSources = async () => {
  try {
    let dataSourcesToCreate = []
    
    if (batchFormData.value.type === 'mysql') {
      // 创建MySQL数据源
      for (const db of selectedMySQLDatabases.value) {
        dataSourcesToCreate.push({
          name: `MySQL - ${db}`,
          type: 'mysql',
          mysql_host: batchFormData.value.mysql_host,
          mysql_port: batchFormData.value.mysql_port,
          mysql_database: db,
          mysql_username: batchFormData.value.mysql_username,
          mysql_password: batchFormData.value.mysql_password,
          description: `MySQL数据库: ${db}`,
          status: 'inactive',
          is_default: false
        })
      }
    } else if (batchFormData.value.type === 'sqlite') {
      // 创建SQLite数据源
      for (const filePath of selectedSQLiteFiles.value) {
        const fileName = filePath.split('\\').pop()
        const name = `SQLite - ${fileName.replace('.sqlite', '').replace('.db', '')}`
        dataSourcesToCreate.push({
          name: name,
          type: 'sqlite',
          sqlite_path: filePath,
          description: `SQLite文件: ${fileName}`,
          status: 'inactive',
          is_default: false
        })
      }
    }
    
    // 初始化批量创建状态
    batchCreating.value = true
    batchCreateProgress.value = {
      total: dataSourcesToCreate.length,
      completed: 0,
      current: ''
    }
    
    // 批量创建
    let successCount = 0
    for (const dataSource of dataSourcesToCreate) {
      try {
        batchCreateProgress.value.current = dataSource.name
        const response = await api.addDataSource(dataSource)
        if (response.type === 'success') {
          successCount++
        }
      } catch (error) {
        console.error(`创建数据源 ${dataSource.name} 失败:`, error)
      } finally {
        batchCreateProgress.value.completed++
      }
    }
    
    showNotification('success', `成功创建 ${successCount} 个数据源`)
    closeBatchCreateModal()
    loadDataSources()
  } catch (error) {
    showNotification('error', '批量创建数据源失败')
    console.error('Error batch creating data sources:', error)
  } finally {
    batchCreating.value = false
  }
}

// 初始化
onMounted(() => {
  loadDataSources()
})
</script>

<style scoped>
/* 自定义样式 */
</style>