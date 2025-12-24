import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  Zap, Bot, Workflow, Store, TrendingUp, Shield, 
  ArrowRight, ChevronRight, Play, Sparkles
} from 'lucide-react'

const features = [
  {
    icon: Workflow,
    title: 'Visual Workflow Builder',
    description: 'Create complex trading strategies with an intuitive drag-and-drop interface. No coding required.',
  },
  {
    icon: Sparkles,
    title: 'AI-Assisted Creation',
    description: 'Describe your strategy in plain English. Our AI builds the workflow for you—vibe coding at its finest.',
  },
  {
    icon: Store,
    title: 'Creator Marketplace',
    description: 'Access battle-tested strategies from experienced traders. Deploy proven agents in minutes.',
  },
  {
    icon: Bot,
    title: '24/7 Autonomous Trading',
    description: 'Your agents never sleep. Monitor markets, analyze data, and execute trades around the clock.',
  },
  {
    icon: TrendingUp,
    title: 'Multi-Asset Support',
    description: 'Trade crypto, stocks, prediction markets, and more—all from a single platform.',
  },
  {
    icon: Shield,
    title: 'Enterprise Security',
    description: 'Bank-grade security with encrypted keys, rate limiting, and comprehensive audit logs.',
  },
]

const exchanges = [
  { name: 'Coinbase', logo: '🔷' },
  { name: 'Hyperliquid', logo: '⚡' },
  { name: 'Alpaca', logo: '🦙' },
  { name: 'Polymarket', logo: '🎯' },
]

const stats = [
  { value: '$2.5B+', label: 'Trading Volume' },
  { value: '50,000+', label: 'Active Agents' },
  { value: '99.9%', label: 'Uptime' },
  { value: '150ms', label: 'Avg Latency' },
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-dark-950 overflow-hidden">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-dark-950/80 backdrop-blur-xl border-b border-white/5">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-neon-cyan to-neon-purple flex items-center justify-center">
              <Zap className="w-6 h-6 text-dark-950" />
            </div>
            <span className="font-display font-bold text-xl text-white">MarketAgent</span>
          </Link>
          
          <div className="hidden md:flex items-center gap-8">
            <a href="#features" className="text-gray-400 hover:text-white transition-colors">Features</a>
            <a href="#marketplace" className="text-gray-400 hover:text-white transition-colors">Marketplace</a>
            <a href="#pricing" className="text-gray-400 hover:text-white transition-colors">Pricing</a>
            <a href="#docs" className="text-gray-400 hover:text-white transition-colors">Docs</a>
          </div>
          
          <div className="flex items-center gap-4">
            <Link to="/login" className="text-gray-400 hover:text-white transition-colors">
              Sign In
            </Link>
            <Link to="/register" className="btn-primary">
              Get Started
            </Link>
          </div>
        </div>
      </nav>
      
      {/* Hero Section */}
      <section className="relative pt-32 pb-20 px-6">
        {/* Background effects */}
        <div className="absolute inset-0 bg-grid opacity-50" />
        <div className="absolute top-20 left-1/4 w-[500px] h-[500px] bg-neon-cyan/10 rounded-full blur-3xl animate-pulse-slow" />
        <div className="absolute top-40 right-1/4 w-[400px] h-[400px] bg-neon-purple/10 rounded-full blur-3xl animate-pulse-slow" />
        <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-[800px] h-[300px] bg-gradient-to-t from-neon-pink/5 to-transparent blur-2xl" />
        
        <div className="relative max-w-7xl mx-auto text-center">
          {/* Badge */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-neon-cyan/10 border border-neon-cyan/20 mb-8"
          >
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-neon-green opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-neon-green"></span>
            </span>
            <span className="text-sm text-neon-cyan">Backed by Galaxy Digital</span>
          </motion.div>
          
          {/* Headline */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="font-display font-bold text-5xl md:text-7xl lg:text-8xl mb-6 leading-tight"
          >
            <span className="text-white">Build Autonomous</span>
            <br />
            <span className="gradient-text">AI Trading Agents</span>
          </motion.h1>
          
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="text-xl text-gray-400 max-w-3xl mx-auto mb-10"
          >
            Create, deploy, and monetize trading strategies that run 24/7. 
            Visual workflows, AI assistance, and a marketplace of proven strategies—
            all in one platform.
          </motion.p>
          
          {/* CTA Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-16"
          >
            <Link to="/register" className="btn-primary flex items-center gap-2 text-lg">
              Start Building <ArrowRight className="w-5 h-5" />
            </Link>
            <button className="btn-secondary flex items-center gap-2 text-lg">
              <Play className="w-5 h-5" /> Watch Demo
            </button>
          </motion.div>
          
          {/* Stats */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            className="grid grid-cols-2 md:grid-cols-4 gap-8 max-w-4xl mx-auto"
          >
            {stats.map((stat, i) => (
              <div key={i} className="text-center">
                <div className="font-display font-bold text-3xl md:text-4xl gradient-text mb-1">
                  {stat.value}
                </div>
                <div className="text-gray-500">{stat.label}</div>
              </div>
            ))}
          </motion.div>
        </div>
      </section>
      
      {/* Exchanges */}
      <section className="py-12 border-y border-white/5 bg-dark-900/50">
        <div className="max-w-7xl mx-auto px-6">
          <p className="text-center text-gray-500 mb-8">
            Connected to major trading venues
          </p>
          <div className="flex items-center justify-center gap-12 flex-wrap">
            {exchanges.map((exchange) => (
              <div key={exchange.name} className="flex items-center gap-3 text-gray-400">
                <span className="text-3xl">{exchange.logo}</span>
                <span className="font-medium text-lg">{exchange.name}</span>
              </div>
            ))}
          </div>
        </div>
      </section>
      
      {/* Features */}
      <section id="features" className="py-24 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="font-display font-bold text-4xl md:text-5xl text-white mb-4">
              Everything You Need
            </h2>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto">
              From strategy creation to execution, we handle the complexity so you can focus on alpha.
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: i * 0.1 }}
                viewport={{ once: true }}
                className="glass-card-hover p-8 group"
              >
                <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-neon-cyan/20 to-neon-purple/20 flex items-center justify-center mb-6 group-hover:shadow-neon-cyan transition-shadow">
                  <feature.icon className="w-7 h-7 text-neon-cyan" />
                </div>
                <h3 className="font-display font-semibold text-xl text-white mb-3">
                  {feature.title}
                </h3>
                <p className="text-gray-400 leading-relaxed">
                  {feature.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>
      
      {/* Marketplace CTA */}
      <section id="marketplace" className="py-24 px-6 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-neon-purple/5 to-transparent" />
        
        <div className="relative max-w-7xl mx-auto">
          <div className="glass-card p-12 md:p-16 text-center">
            <h2 className="font-display font-bold text-4xl md:text-5xl text-white mb-6">
              Creator Marketplace
            </h2>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-10">
              Browse hundreds of proven strategies from experienced traders. 
              Deploy in minutes, earn while you sleep.
            </p>
            <Link to="/register" className="btn-primary inline-flex items-center gap-2 text-lg">
              Explore Templates <ChevronRight className="w-5 h-5" />
            </Link>
          </div>
        </div>
      </section>
      
      {/* Footer */}
      <footer className="py-12 px-6 border-t border-white/5">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-neon-cyan to-neon-purple flex items-center justify-center">
                <Zap className="w-5 h-5 text-dark-950" />
              </div>
              <span className="font-display font-bold text-lg text-white">MarketAgent</span>
            </div>
            
            <div className="flex items-center gap-6 text-gray-500 text-sm">
              <a href="#" className="hover:text-white transition-colors">Terms</a>
              <a href="#" className="hover:text-white transition-colors">Privacy</a>
              <a href="#" className="hover:text-white transition-colors">Docs</a>
              <a href="#" className="hover:text-white transition-colors">Support</a>
            </div>
            
            <p className="text-gray-500 text-sm">
              © 2024 MarketAgent. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}

