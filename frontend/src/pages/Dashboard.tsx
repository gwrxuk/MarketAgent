import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { 
  Bot, TrendingUp, TrendingDown, DollarSign, 
  Activity, Plus, ArrowUpRight, Zap, Clock
} from 'lucide-react'
import { useAuthStore } from '../store/auth'

// Mock data for demo
const stats = [
  { label: 'Total P&L', value: '+$12,458.32', change: '+24.5%', trend: 'up', icon: DollarSign },
  { label: 'Active Agents', value: '5', change: '+2 this week', trend: 'up', icon: Bot },
  { label: 'Win Rate', value: '68.4%', change: '+5.2%', trend: 'up', icon: TrendingUp },
  { label: 'Total Trades', value: '342', change: '23 today', trend: 'neutral', icon: Activity },
]

const recentAgents = [
  { id: '1', name: 'BTC Momentum Bot', status: 'active', pnl: '+$3,245', trades: 45, winRate: 72 },
  { id: '2', name: 'ETH DCA Strategy', status: 'active', pnl: '+$1,890', trades: 30, winRate: 65 },
  { id: '3', name: 'Sentiment Trader', status: 'paused', pnl: '+$567', trades: 15, winRate: 60 },
  { id: '4', name: 'Whale Watcher', status: 'active', pnl: '+$2,100', trades: 28, winRate: 75 },
]

const recentTrades = [
  { id: '1', agent: 'BTC Momentum', side: 'buy', asset: 'BTC/USDT', amount: '$500', price: '67,234.50', time: '2 min ago' },
  { id: '2', agent: 'ETH DCA', side: 'buy', asset: 'ETH/USDT', amount: '$100', price: '3,456.78', time: '15 min ago' },
  { id: '3', agent: 'Whale Watcher', side: 'sell', asset: 'SOL/USDT', amount: '$750', price: '145.32', time: '1 hour ago' },
]

export default function Dashboard() {
  const user = useAuthStore((state) => state.user)
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display font-bold text-3xl text-white mb-2">
            Welcome back, {user?.username || 'Trader'}
          </h1>
          <p className="text-gray-400">
            Here's what's happening with your agents today.
          </p>
        </div>
        <Link to="/agents/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-5 h-5" />
          New Agent
        </Link>
      </div>
      
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="stat-card"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-neon-cyan/20 to-neon-purple/20 flex items-center justify-center">
                <stat.icon className="w-6 h-6 text-neon-cyan" />
              </div>
              {stat.trend === 'up' && (
                <div className="flex items-center gap-1 text-neon-green text-sm">
                  <TrendingUp className="w-4 h-4" />
                  {stat.change}
                </div>
              )}
              {stat.trend === 'down' && (
                <div className="flex items-center gap-1 text-red-400 text-sm">
                  <TrendingDown className="w-4 h-4" />
                  {stat.change}
                </div>
              )}
              {stat.trend === 'neutral' && (
                <div className="text-gray-400 text-sm">{stat.change}</div>
              )}
            </div>
            <div className="font-display font-bold text-2xl text-white mb-1">
              {stat.value}
            </div>
            <div className="text-gray-400 text-sm">{stat.label}</div>
          </motion.div>
        ))}
      </div>
      
      {/* Main Content Grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Active Agents */}
        <div className="lg:col-span-2 glass-card p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="font-display font-semibold text-xl text-white">
              Your Agents
            </h2>
            <Link to="/agents" className="text-neon-cyan hover:underline text-sm flex items-center gap-1">
              View all <ArrowUpRight className="w-4 h-4" />
            </Link>
          </div>
          
          <div className="space-y-4">
            {recentAgents.map((agent) => (
              <Link
                key={agent.id}
                to={`/agents/${agent.id}`}
                className="flex items-center justify-between p-4 rounded-xl bg-dark-800/50 hover:bg-dark-700/50 transition-colors group"
              >
                <div className="flex items-center gap-4">
                  <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                    agent.status === 'active' 
                      ? 'bg-neon-green/20' 
                      : 'bg-gray-500/20'
                  }`}>
                    <Bot className={`w-5 h-5 ${
                      agent.status === 'active' ? 'text-neon-green' : 'text-gray-500'
                    }`} />
                  </div>
                  <div>
                    <div className="font-medium text-white group-hover:text-neon-cyan transition-colors">
                      {agent.name}
                    </div>
                    <div className="text-sm text-gray-500">
                      {agent.trades} trades • {agent.winRate}% win rate
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="font-mono font-medium text-neon-green">
                    {agent.pnl}
                  </div>
                  <div className={`text-xs px-2 py-0.5 rounded-full ${
                    agent.status === 'active'
                      ? 'bg-neon-green/20 text-neon-green'
                      : 'bg-gray-500/20 text-gray-500'
                  }`}>
                    {agent.status}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
        
        {/* Recent Trades */}
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="font-display font-semibold text-xl text-white">
              Recent Trades
            </h2>
            <Link to="/analytics" className="text-neon-cyan hover:underline text-sm flex items-center gap-1">
              View all <ArrowUpRight className="w-4 h-4" />
            </Link>
          </div>
          
          <div className="space-y-4">
            {recentTrades.map((trade) => (
              <div key={trade.id} className="flex items-center gap-4 p-3 rounded-lg bg-dark-800/50">
                <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${
                  trade.side === 'buy' ? 'bg-neon-green/20' : 'bg-red-500/20'
                }`}>
                  {trade.side === 'buy' ? (
                    <TrendingUp className="w-4 h-4 text-neon-green" />
                  ) : (
                    <TrendingDown className="w-4 h-4 text-red-400" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="font-medium text-white text-sm truncate">
                    {trade.asset}
                  </div>
                  <div className="text-xs text-gray-500">
                    {trade.agent}
                  </div>
                </div>
                <div className="text-right">
                  <div className="font-mono text-sm text-white">
                    {trade.amount}
                  </div>
                  <div className="flex items-center gap-1 text-xs text-gray-500">
                    <Clock className="w-3 h-3" />
                    {trade.time}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      
      {/* Quick Actions */}
      <div className="grid md:grid-cols-3 gap-6">
        <Link to="/agents/new" className="glass-card-hover p-6 group">
          <div className="w-12 h-12 rounded-xl bg-neon-cyan/20 flex items-center justify-center mb-4 group-hover:shadow-neon-cyan transition-shadow">
            <Zap className="w-6 h-6 text-neon-cyan" />
          </div>
          <h3 className="font-display font-semibold text-lg text-white mb-2">
            Create Agent
          </h3>
          <p className="text-gray-400 text-sm">
            Build a new trading agent with visual workflows
          </p>
        </Link>
        
        <Link to="/vibe" className="glass-card-hover p-6 group">
          <div className="w-12 h-12 rounded-xl bg-neon-purple/20 flex items-center justify-center mb-4 group-hover:shadow-neon-pink transition-shadow">
            <Activity className="w-6 h-6 text-neon-purple" />
          </div>
          <h3 className="font-display font-semibold text-lg text-white mb-2">
            Vibe Coding
          </h3>
          <p className="text-gray-400 text-sm">
            Describe your strategy and let AI build it
          </p>
        </Link>
        
        <Link to="/marketplace" className="glass-card-hover p-6 group">
          <div className="w-12 h-12 rounded-xl bg-neon-green/20 flex items-center justify-center mb-4 group-hover:shadow-neon-green transition-shadow">
            <DollarSign className="w-6 h-6 text-neon-green" />
          </div>
          <h3 className="font-display font-semibold text-lg text-white mb-2">
            Marketplace
          </h3>
          <p className="text-gray-400 text-sm">
            Deploy proven strategies from top creators
          </p>
        </Link>
      </div>
    </div>
  )
}

