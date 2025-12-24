import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  Bot, Play, Pause, Settings, TrendingUp, TrendingDown,
  Activity, Clock, DollarSign, BarChart3, Edit
} from 'lucide-react'

export default function AgentDetail() {
  const { id } = useParams()
  
  // Mock agent data
  const agent = {
    id,
    name: 'BTC Momentum Bot',
    description: 'Trend-following strategy for Bitcoin using momentum indicators',
    status: 'active',
    totalPnl: 12450.32,
    winRate: 68.4,
    totalTrades: 145,
    sharpeRatio: 2.4,
    maxDrawdown: -8.5,
    lastExecuted: '2 minutes ago',
    createdAt: 'Jan 15, 2024',
  }
  
  const recentTrades = [
    { id: '1', side: 'buy', asset: 'BTC/USDT', amount: 500, price: 67234.50, pnl: 125, time: '2 min ago' },
    { id: '2', side: 'sell', asset: 'BTC/USDT', amount: 750, price: 67890.00, pnl: 340, time: '1 hour ago' },
    { id: '3', side: 'buy', asset: 'BTC/USDT', amount: 500, price: 66500.00, pnl: -50, time: '3 hours ago' },
  ]
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-4">
          <div className={`w-16 h-16 rounded-xl flex items-center justify-center ${
            agent.status === 'active' ? 'bg-neon-green/20' : 'bg-gray-500/20'
          }`}>
            <Bot className={`w-8 h-8 ${
              agent.status === 'active' ? 'text-neon-green' : 'text-gray-500'
            }`} />
          </div>
          <div>
            <div className="flex items-center gap-3 mb-1">
              <h1 className="font-display font-bold text-3xl text-white">
                {agent.name}
              </h1>
              <span className={`px-3 py-1 rounded-full text-sm ${
                agent.status === 'active'
                  ? 'bg-neon-green/20 text-neon-green'
                  : 'bg-gray-500/20 text-gray-500'
              }`}>
                {agent.status}
              </span>
            </div>
            <p className="text-gray-400">{agent.description}</p>
          </div>
        </div>
        
        <div className="flex items-center gap-3">
          <button className="btn-secondary flex items-center gap-2">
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
          <Link to={`/agents/${id}/edit`} className="btn-primary flex items-center gap-2">
            <Edit className="w-4 h-4" /> Edit Strategy
          </Link>
        </div>
      </div>
      
      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <DollarSign className="w-4 h-4" /> Total P&L
          </div>
          <div className={`font-display font-bold text-2xl ${agent.totalPnl >= 0 ? 'text-neon-green' : 'text-red-400'}`}>
            {agent.totalPnl >= 0 ? '+' : ''}${agent.totalPnl.toLocaleString()}
          </div>
        </motion.div>
        
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <TrendingUp className="w-4 h-4" /> Win Rate
          </div>
          <div className="font-display font-bold text-2xl text-white">{agent.winRate}%</div>
        </motion.div>
        
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <Activity className="w-4 h-4" /> Total Trades
          </div>
          <div className="font-display font-bold text-2xl text-white">{agent.totalTrades}</div>
        </motion.div>
        
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <BarChart3 className="w-4 h-4" /> Sharpe Ratio
          </div>
          <div className="font-display font-bold text-2xl text-neon-cyan">{agent.sharpeRatio}</div>
        </motion.div>
        
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <TrendingDown className="w-4 h-4" /> Max Drawdown
          </div>
          <div className="font-display font-bold text-2xl text-red-400">{agent.maxDrawdown}%</div>
        </motion.div>
        
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }} className="stat-card">
          <div className="flex items-center gap-2 text-gray-400 text-sm mb-2">
            <Clock className="w-4 h-4" /> Last Run
          </div>
          <div className="font-display font-bold text-lg text-white">{agent.lastExecuted}</div>
        </motion.div>
      </div>
      
      {/* Charts & Trades */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Equity Chart Placeholder */}
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">Performance</h3>
          <div className="h-64 flex items-center justify-center border border-dashed border-white/10 rounded-lg">
            <span className="text-gray-500">Equity curve chart</span>
          </div>
        </div>
        
        {/* Recent Trades */}
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">Recent Trades</h3>
          <div className="space-y-3">
            {recentTrades.map((trade) => (
              <div key={trade.id} className="flex items-center justify-between p-3 rounded-lg bg-dark-800/50">
                <div className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${
                    trade.side === 'buy' ? 'bg-neon-green/20' : 'bg-red-500/20'
                  }`}>
                    {trade.side === 'buy' ? (
                      <TrendingUp className="w-4 h-4 text-neon-green" />
                    ) : (
                      <TrendingDown className="w-4 h-4 text-red-400" />
                    )}
                  </div>
                  <div>
                    <div className="font-medium text-white">{trade.asset}</div>
                    <div className="text-xs text-gray-500">${trade.price.toLocaleString()}</div>
                  </div>
                </div>
                <div className="text-right">
                  <div className={`font-mono ${trade.pnl >= 0 ? 'text-neon-green' : 'text-red-400'}`}>
                    {trade.pnl >= 0 ? '+' : ''}{trade.pnl}
                  </div>
                  <div className="text-xs text-gray-500">{trade.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

