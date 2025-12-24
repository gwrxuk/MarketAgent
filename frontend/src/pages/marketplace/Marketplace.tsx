import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search, Filter, Star, Users, TrendingUp, Shield } from 'lucide-react'

const templates = [
  {
    slug: 'btc-momentum-pro',
    name: 'BTC Momentum Pro',
    tagline: 'Battle-tested trend following strategy',
    creator: 'CryptoWhale',
    rating: 4.8,
    reviews: 142,
    users: 1250,
    roi: 156,
    verified: true,
    price: 49,
    category: 'Crypto',
  },
  {
    slug: 'whale-tracker',
    name: 'Whale Tracker Elite',
    tagline: 'Follow smart money movements',
    creator: 'OnChainPro',
    rating: 4.6,
    reviews: 89,
    users: 890,
    roi: 89,
    verified: true,
    price: 0,
    category: 'On-Chain',
  },
  {
    slug: 'sentiment-alpha',
    name: 'Sentiment Alpha',
    tagline: 'AI-powered social sentiment trading',
    creator: 'AlphaLabs',
    rating: 4.5,
    reviews: 67,
    users: 540,
    roi: 72,
    verified: false,
    price: 29,
    category: 'Sentiment',
  },
  {
    slug: 'dca-maximizer',
    name: 'DCA Maximizer',
    tagline: 'Intelligent dollar-cost averaging',
    creator: 'InvestBot',
    rating: 4.9,
    reviews: 234,
    users: 3200,
    roi: 45,
    verified: true,
    price: 0,
    category: 'DCA',
  },
]

export default function Marketplace() {
  const [searchQuery, setSearchQuery] = useState('')
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="font-display font-bold text-3xl text-white mb-2">
          Creator Marketplace
        </h1>
        <p className="text-gray-400">
          Deploy battle-tested strategies from top creators
        </p>
      </div>
      
      {/* Search & Filters */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
          <input
            type="text"
            placeholder="Search templates..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input-field pl-12"
          />
        </div>
        
        <button className="btn-ghost flex items-center gap-2">
          <Filter className="w-5 h-5" />
          Filters
        </button>
      </div>
      
      {/* Featured Banner */}
      <div className="glass-card p-8 bg-gradient-to-r from-neon-purple/20 to-neon-pink/20 border-neon-purple/30">
        <div className="flex items-center gap-2 text-neon-purple mb-2">
          <Star className="w-5 h-5" fill="currentColor" />
          <span className="font-semibold">Featured</span>
        </div>
        <h2 className="font-display font-bold text-2xl text-white mb-2">
          Top Performing Templates This Month
        </h2>
        <p className="text-gray-400 mb-4">
          Curated selection of the best-performing strategies verified by our team.
        </p>
        <Link to="/marketplace/btc-momentum-pro" className="btn-primary inline-flex">
          Explore Featured
        </Link>
      </div>
      
      {/* Templates Grid */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {templates.map((template, i) => (
          <motion.div
            key={template.slug}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Link
              to={`/marketplace/${template.slug}`}
              className="glass-card-hover block p-6 group"
            >
              {/* Header */}
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-display font-semibold text-lg text-white group-hover:text-neon-cyan transition-colors">
                      {template.name}
                    </h3>
                    {template.verified && (
                      <Shield className="w-4 h-4 text-neon-green" />
                    )}
                  </div>
                  <p className="text-sm text-gray-400">{template.tagline}</p>
                </div>
                <span className="px-2 py-1 bg-dark-700 rounded text-xs text-gray-400">
                  {template.category}
                </span>
              </div>
              
              {/* Stats */}
              <div className="grid grid-cols-3 gap-4 mb-4">
                <div>
                  <div className="flex items-center gap-1">
                    <Star className="w-4 h-4 text-neon-yellow" fill="currentColor" />
                    <span className="font-medium text-white">{template.rating}</span>
                  </div>
                  <div className="text-xs text-gray-500">{template.reviews} reviews</div>
                </div>
                <div>
                  <div className="flex items-center gap-1">
                    <Users className="w-4 h-4 text-neon-cyan" />
                    <span className="font-medium text-white">{template.users}</span>
                  </div>
                  <div className="text-xs text-gray-500">users</div>
                </div>
                <div>
                  <div className="flex items-center gap-1">
                    <TrendingUp className="w-4 h-4 text-neon-green" />
                    <span className="font-medium text-neon-green">+{template.roi}%</span>
                  </div>
                  <div className="text-xs text-gray-500">ROI</div>
                </div>
              </div>
              
              {/* Footer */}
              <div className="flex items-center justify-between pt-4 border-t border-white/5">
                <span className="text-sm text-gray-500">by {template.creator}</span>
                <span className={`font-display font-bold ${
                  template.price === 0 ? 'text-neon-green' : 'text-white'
                }`}>
                  {template.price === 0 ? 'Free' : `$${template.price}`}
                </span>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  )
}

