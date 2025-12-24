import { useParams, Link } from 'react-router-dom'
import { Star, Users, TrendingUp, Shield, Download, Play } from 'lucide-react'

export default function TemplateDetail() {
  const { slug } = useParams()
  
  return (
    <div className="space-y-8">
      <div className="glass-card p-8">
        <div className="flex items-center gap-2 text-neon-green mb-4">
          <Shield className="w-5 h-5" />
          <span className="font-medium">Verified Template</span>
        </div>
        <h1 className="font-display font-bold text-3xl text-white mb-2">
          BTC Momentum Pro
        </h1>
        <p className="text-gray-400 mb-6">
          Battle-tested trend following strategy that has delivered consistent returns.
        </p>
        
        <div className="flex items-center gap-8 mb-6">
          <div className="flex items-center gap-2">
            <Star className="w-5 h-5 text-neon-yellow" fill="currentColor" />
            <span className="font-bold text-white">4.8</span>
            <span className="text-gray-500">(142 reviews)</span>
          </div>
          <div className="flex items-center gap-2">
            <Users className="w-5 h-5 text-neon-cyan" />
            <span className="font-bold text-white">1,250</span>
            <span className="text-gray-500">users</span>
          </div>
          <div className="flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-neon-green" />
            <span className="font-bold text-neon-green">+156%</span>
            <span className="text-gray-500">ROI</span>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          <button className="btn-primary flex items-center gap-2">
            <Download className="w-5 h-5" />
            Deploy Template ($49)
          </button>
          <button className="btn-secondary flex items-center gap-2">
            <Play className="w-5 h-5" />
            Preview
          </button>
        </div>
      </div>
      
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">About</h3>
          <p className="text-gray-400">
            This template uses a sophisticated momentum-based approach to identify 
            trend changes in Bitcoin's price action. It combines multiple technical 
            indicators with AI-powered sentiment analysis to generate high-probability 
            trade signals.
          </p>
        </div>
        
        <div className="glass-card p-6">
          <h3 className="font-display font-semibold text-lg text-white mb-4">Requirements</h3>
          <ul className="space-y-2 text-gray-400">
            <li>• Minimum capital: $1,000</li>
            <li>• Exchanges: Coinbase, Binance</li>
            <li>• Risk level: Moderate</li>
          </ul>
        </div>
      </div>
      
      <div className="text-center">
        <Link to="/marketplace" className="text-neon-cyan hover:underline">
          ← Back to Marketplace
        </Link>
      </div>
    </div>
  )
}

