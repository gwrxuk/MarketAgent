import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sparkles, Send, Loader2, Zap, ArrowRight } from 'lucide-react'
import toast from 'react-hot-toast'

const quickStarts = [
  {
    id: 'dca-btc',
    title: 'Bitcoin DCA Bot',
    prompt: 'Create a simple DCA bot that buys $100 of Bitcoin every day',
    icon: '₿',
  },
  {
    id: 'sentiment',
    title: 'Sentiment Trader',
    prompt: 'Create an agent that trades based on Twitter sentiment for crypto',
    icon: '💬',
  },
  {
    id: 'whale',
    title: 'Whale Watcher',
    prompt: 'Create an agent that alerts me when whales move crypto to exchanges',
    icon: '🐋',
  },
  {
    id: 'rsi',
    title: 'RSI Strategy',
    prompt: 'Create a mean reversion strategy using RSI indicators',
    icon: '📊',
  },
]

export default function VibeCoding() {
  const navigate = useNavigate()
  const [prompt, setPrompt] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([])
  
  const handleGenerate = async () => {
    if (!prompt.trim()) return
    
    setIsGenerating(true)
    setMessages([...messages, { role: 'user', content: prompt }])
    
    // Simulate AI response
    setTimeout(() => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Great! I'll help you create that strategy. Based on your description, I'm designing an agent with:

**Triggers:**
- Schedule trigger (daily at market open)

**Data Sources:**
- Market data for BTC/USDT
- Social sentiment analysis

**Analysis:**
- AI-powered decision making

**Actions:**
- Buy orders with risk management

Would you like me to create this agent? You can also refine the strategy by telling me more details.`
      }])
      setIsGenerating(false)
      setPrompt('')
    }, 2000)
  }
  
  const handleQuickStart = (quickPrompt: string) => {
    setPrompt(quickPrompt)
  }
  
  const handleCreateAgent = () => {
    toast.success('Agent created! Redirecting to editor...')
    navigate('/agents/new')
  }
  
  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="text-center">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-neon-purple/10 border border-neon-purple/20 mb-4">
          <Sparkles className="w-5 h-5 text-neon-purple" />
          <span className="text-neon-purple font-medium">AI-Powered</span>
        </div>
        <h1 className="font-display font-bold text-4xl text-white mb-4">
          Vibe Coding
        </h1>
        <p className="text-gray-400 text-lg">
          Describe your trading strategy in plain English. Our AI will build it for you.
        </p>
      </div>
      
      {/* Quick Start Templates */}
      {messages.length === 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid md:grid-cols-2 gap-4"
        >
          {quickStarts.map((item) => (
            <button
              key={item.id}
              onClick={() => handleQuickStart(item.prompt)}
              className="glass-card-hover p-6 text-left group"
            >
              <span className="text-3xl mb-3 block">{item.icon}</span>
              <h3 className="font-display font-semibold text-lg text-white group-hover:text-neon-cyan transition-colors mb-2">
                {item.title}
              </h3>
              <p className="text-sm text-gray-400">{item.prompt}</p>
            </button>
          ))}
        </motion.div>
      )}
      
      {/* Chat Messages */}
      {messages.length > 0 && (
        <div className="glass-card p-6 space-y-4 max-h-[400px] overflow-y-auto">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] p-4 rounded-xl ${
                  msg.role === 'user'
                    ? 'bg-neon-cyan/20 text-white'
                    : 'bg-dark-700 text-gray-300'
                }`}
              >
                <div className="whitespace-pre-wrap">{msg.content}</div>
              </div>
            </div>
          ))}
          
          {isGenerating && (
            <div className="flex justify-start">
              <div className="bg-dark-700 p-4 rounded-xl flex items-center gap-2">
                <Loader2 className="w-5 h-5 text-neon-purple animate-spin" />
                <span className="text-gray-400">Designing your strategy...</span>
              </div>
            </div>
          )}
        </div>
      )}
      
      {/* Create Agent Button */}
      {messages.length > 1 && !isGenerating && (
        <div className="flex justify-center">
          <button onClick={handleCreateAgent} className="btn-primary flex items-center gap-2">
            <Zap className="w-5 h-5" />
            Create Agent
            <ArrowRight className="w-5 h-5" />
          </button>
        </div>
      )}
      
      {/* Input */}
      <div className="glass-card p-4">
        <div className="flex items-center gap-4">
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
            placeholder="Describe your trading strategy..."
            className="flex-1 bg-transparent border-none focus:outline-none text-white placeholder-gray-500"
          />
          <button
            onClick={handleGenerate}
            disabled={isGenerating || !prompt.trim()}
            className="p-3 rounded-xl bg-gradient-to-r from-neon-purple to-neon-pink text-white disabled:opacity-50 transition-opacity"
          >
            {isGenerating ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

