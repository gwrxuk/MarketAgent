import { BarChart3, TrendingUp, DollarSign, Activity } from 'lucide-react'

export default function Analytics() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display font-bold text-3xl text-white mb-2">Analytics</h1>
        <p className="text-gray-400">Track performance across all your agents</p>
      </div>
      
      <div className="grid md:grid-cols-4 gap-6">
        {[
          { label: 'Total P&L', value: '+$24,890', icon: DollarSign, color: 'neon-green' },
          { label: 'Win Rate', value: '68.4%', icon: TrendingUp, color: 'neon-cyan' },
          { label: 'Total Trades', value: '1,234', icon: Activity, color: 'neon-purple' },
          { label: 'Active Agents', value: '5', icon: BarChart3, color: 'neon-pink' },
        ].map((stat, i) => (
          <div key={i} className="stat-card">
            <stat.icon className={`w-6 h-6 text-${stat.color} mb-2`} />
            <div className="font-display font-bold text-2xl text-white">{stat.value}</div>
            <div className="text-gray-500 text-sm">{stat.label}</div>
          </div>
        ))}
      </div>
      
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">Portfolio Value</h3>
          <div className="h-64 flex items-center justify-center border border-dashed border-white/10 rounded-lg">
            <span className="text-gray-500">Equity curve chart</span>
          </div>
        </div>
        
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">Agent Performance</h3>
          <div className="h-64 flex items-center justify-center border border-dashed border-white/10 rounded-lg">
            <span className="text-gray-500">Agent comparison chart</span>
          </div>
        </div>
      </div>
    </div>
  )
}

