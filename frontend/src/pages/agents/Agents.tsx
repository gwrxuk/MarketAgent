import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  Plus, Bot, Search, Filter, Play, Pause, 
  MoreVertical, TrendingUp, Clock, Activity
} from 'lucide-react'

// Mock agents data
const mockAgents = [
  {
    id: '1',
    name: 'BTC Momentum Bot',
    description: 'Trend-following strategy for Bitcoin',
    status: 'active',
    type: 'trend_following',
    trades: 145,
    winRate: 68,
    totalPnl: 12450.32,
    lastExecuted: '2 minutes ago',
    exchanges: ['coinbase', 'binance'],
  },
  {
    id: '2',
    name: 'ETH DCA Strategy',
    description: 'Dollar-cost averaging into Ethereum',
    status: 'active',
    type: 'dca',
    trades: 90,
    winRate: 100,
    totalPnl: 4200.00,
    lastExecuted: '1 hour ago',
    exchanges: ['coinbase'],
  },
  {
    id: '3',
    name: 'Sentiment Analyzer',
    description: 'Trade based on social sentiment signals',
    status: 'paused',
    type: 'sentiment',
    trades: 45,
    winRate: 55,
    totalPnl: -320.50,
    lastExecuted: '1 day ago',
    exchanges: ['alpaca'],
  },
  {
    id: '4',
    name: 'Whale Watcher Pro',
    description: 'Follow large wallet movements',
    status: 'active',
    type: 'custom',
    trades: 78,
    winRate: 72,
    totalPnl: 8900.00,
    lastExecuted: '5 minutes ago',
    exchanges: ['coinbase', 'hyperliquid'],
  },
]

export default function Agents() {
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  
  const filteredAgents = mockAgents.filter(agent => {
    const matchesSearch = agent.name.toLowerCase().includes(searchQuery.toLowerCase())
    const matchesStatus = statusFilter === 'all' || agent.status === statusFilter
    return matchesSearch && matchesStatus
  })
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display font-bold text-3xl text-white mb-2">
            Your Agents
          </h1>
          <p className="text-gray-400">
            Manage and monitor your autonomous trading agents
          </p>
        </div>
        <Link to="/agents/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-5 h-5" />
          Create Agent
        </Link>
      </div>
      
      {/* Filters */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
          <input
            type="text"
            placeholder="Search agents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input-field pl-12"
          />
        </div>
        
        <div className="flex items-center gap-2">
          <Filter className="w-5 h-5 text-gray-500" />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="input-field w-auto"
          >
            <option value="all">All Status</option>
            <option value="active">Active</option>
            <option value="paused">Paused</option>
            <option value="stopped">Stopped</option>
          </select>
        </div>
      </div>
      
      {/* Agents Grid */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredAgents.map((agent, i) => (
          <motion.div
            key={agent.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="glass-card-hover overflow-hidden group"
          >
            <Link to={`/agents/${agent.id}`} className="block p-6">
              {/* Header */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                    agent.status === 'active'
                      ? 'bg-neon-green/20'
                      : 'bg-gray-500/20'
                  }`}>
                    <Bot className={`w-6 h-6 ${
                      agent.status === 'active' ? 'text-neon-green' : 'text-gray-500'
                    }`} />
                  </div>
                  <div>
                    <h3 className="font-display font-semibold text-lg text-white group-hover:text-neon-cyan transition-colors">
                      {agent.name}
                    </h3>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      agent.status === 'active'
                        ? 'bg-neon-green/20 text-neon-green'
                        : 'bg-gray-500/20 text-gray-500'
                    }`}>
                      {agent.status}
                    </span>
                  </div>
                </div>
                <button className="p-2 text-gray-500 hover:text-white opacity-0 group-hover:opacity-100 transition-opacity">
                  <MoreVertical className="w-5 h-5" />
                </button>
              </div>
              
              <p className="text-gray-400 text-sm mb-4 line-clamp-2">
                {agent.description}
              </p>
              
              {/* Stats */}
              <div className="grid grid-cols-3 gap-4 mb-4">
                <div>
                  <div className={`font-mono font-bold ${
                    agent.totalPnl >= 0 ? 'text-neon-green' : 'text-red-400'
                  }`}>
                    {agent.totalPnl >= 0 ? '+' : ''}{agent.totalPnl.toLocaleString('en-US', { style: 'currency', currency: 'USD' })}
                  </div>
                  <div className="text-xs text-gray-500">Total P&L</div>
                </div>
                <div>
                  <div className="font-mono font-bold text-white">
                    {agent.winRate}%
                  </div>
                  <div className="text-xs text-gray-500">Win Rate</div>
                </div>
                <div>
                  <div className="font-mono font-bold text-white">
                    {agent.trades}
                  </div>
                  <div className="text-xs text-gray-500">Trades</div>
                </div>
              </div>
              
              {/* Footer */}
              <div className="flex items-center justify-between text-sm text-gray-500">
                <div className="flex items-center gap-1">
                  <Clock className="w-4 h-4" />
                  {agent.lastExecuted}
                </div>
                <div className="flex items-center gap-2">
                  {agent.exchanges.map(ex => (
                    <span key={ex} className="px-2 py-0.5 bg-dark-700 rounded text-xs">
                      {ex}
                    </span>
                  ))}
                </div>
              </div>
            </Link>
            
            {/* Quick Actions */}
            <div className="flex border-t border-white/5">
              <button className="flex-1 py-3 text-gray-400 hover:text-neon-green hover:bg-neon-green/10 transition-colors flex items-center justify-center gap-2">
                {agent.status === 'active' ? (
                  <>
                    <Pause className="w-4 h-4" /> Pause
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4" /> Start
                  </>
                )}
              </button>
              <Link
                to={`/agents/${agent.id}/edit`}
                className="flex-1 py-3 text-gray-400 hover:text-neon-cyan hover:bg-neon-cyan/10 transition-colors flex items-center justify-center gap-2 border-l border-white/5"
              >
                <Activity className="w-4 h-4" /> Edit
              </Link>
            </div>
          </motion.div>
        ))}
        
        {/* Create New Agent Card */}
        <Link
          to="/agents/new"
          className="glass-card border-2 border-dashed border-white/10 hover:border-neon-cyan/30 flex flex-col items-center justify-center p-8 min-h-[300px] transition-all group"
        >
          <div className="w-16 h-16 rounded-xl bg-neon-cyan/10 flex items-center justify-center mb-4 group-hover:bg-neon-cyan/20 transition-colors">
            <Plus className="w-8 h-8 text-neon-cyan" />
          </div>
          <h3 className="font-display font-semibold text-lg text-white mb-2">
            Create New Agent
          </h3>
          <p className="text-gray-500 text-sm text-center">
            Build a new autonomous trading agent with visual workflows
          </p>
        </Link>
      </div>
      
      {/* Empty State */}
      {filteredAgents.length === 0 && searchQuery && (
        <div className="text-center py-12">
          <Bot className="w-16 h-16 text-gray-600 mx-auto mb-4" />
          <h3 className="font-display font-semibold text-xl text-white mb-2">
            No agents found
          </h3>
          <p className="text-gray-400">
            Try adjusting your search or filters
          </p>
        </div>
      )}
    </div>
  )
}

