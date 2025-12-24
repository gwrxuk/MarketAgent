import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  addEdge,
  useNodesState,
  useEdgesState,
  Connection,
  Edge,
  Node,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { motion } from 'framer-motion'
import { 
  Save, Play, Sparkles, Plus, Zap, Database, 
  Brain, GitBranch, ShoppingCart, Bell
} from 'lucide-react'
import toast from 'react-hot-toast'

// Node type categories
const nodeCategories = [
  {
    name: 'Triggers',
    icon: Zap,
    color: 'neon-green',
    nodes: [
      { type: 'trigger_schedule', label: 'Schedule', description: 'Time-based trigger' },
      { type: 'trigger_price', label: 'Price Alert', description: 'Price threshold trigger' },
      { type: 'trigger_sentiment', label: 'Sentiment', description: 'Social sentiment trigger' },
    ]
  },
  {
    name: 'Data',
    icon: Database,
    color: 'neon-cyan',
    nodes: [
      { type: 'data_market', label: 'Market Data', description: 'Fetch price/volume data' },
      { type: 'data_sentiment', label: 'Sentiment Data', description: 'Social sentiment analysis' },
      { type: 'data_onchain', label: 'On-Chain', description: 'Blockchain data' },
    ]
  },
  {
    name: 'Analysis',
    icon: Brain,
    color: 'neon-purple',
    nodes: [
      { type: 'analysis_ai', label: 'AI Analysis', description: 'GPT-powered analysis' },
      { type: 'analysis_indicator', label: 'Technical', description: 'Technical indicators' },
    ]
  },
  {
    name: 'Logic',
    icon: GitBranch,
    color: 'neon-yellow',
    nodes: [
      { type: 'logic_condition', label: 'Condition', description: 'If/else branching' },
      { type: 'logic_delay', label: 'Delay', description: 'Wait before continuing' },
    ]
  },
  {
    name: 'Actions',
    icon: ShoppingCart,
    color: 'neon-orange',
    nodes: [
      { type: 'action_buy', label: 'Buy', description: 'Execute buy order' },
      { type: 'action_sell', label: 'Sell', description: 'Execute sell order' },
      { type: 'action_dca', label: 'DCA', description: 'Dollar-cost average' },
    ]
  },
  {
    name: 'Notify',
    icon: Bell,
    color: 'neon-pink',
    nodes: [
      { type: 'notify_discord', label: 'Discord', description: 'Send Discord alert' },
      { type: 'notify_telegram', label: 'Telegram', description: 'Send Telegram alert' },
    ]
  },
]

// Custom node component
function CustomNode({ data }: { data: { label: string; type: string } }) {
  const getNodeStyle = (type: string) => {
    if (type.startsWith('trigger_')) return 'workflow-node-trigger'
    if (type.startsWith('data_')) return 'workflow-node-data'
    if (type.startsWith('analysis_')) return 'workflow-node-analysis'
    if (type.startsWith('action_')) return 'workflow-node-action'
    if (type.startsWith('notify_')) return 'workflow-node-notify'
    return 'workflow-node'
  }
  
  return (
    <div className={`${getNodeStyle(data.type)} px-4 py-3 min-w-[150px]`}>
      <div className="font-medium text-white text-sm">{data.label}</div>
      <div className="text-xs text-gray-400 mt-1">{data.type.split('_')[0]}</div>
    </div>
  )
}

const nodeTypes = { custom: CustomNode }

const initialNodes: Node[] = [
  {
    id: 'trigger-1',
    type: 'custom',
    position: { x: 100, y: 200 },
    data: { label: 'Price Alert', type: 'trigger_price' },
  },
]

const initialEdges: Edge[] = []

export default function AgentBuilder() {
  const navigate = useNavigate()
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes)
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges)
  const [agentName, setAgentName] = useState('My Trading Agent')
  const [selectedCategory, setSelectedCategory] = useState(0)
  
  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  )
  
  const addNode = (nodeType: string, label: string) => {
    const newNode: Node = {
      id: `${nodeType}-${Date.now()}`,
      type: 'custom',
      position: { x: 300 + Math.random() * 200, y: 100 + Math.random() * 300 },
      data: { label, type: nodeType },
    }
    setNodes((nds) => [...nds, newNode])
    toast.success(`Added ${label} node`)
  }
  
  const handleSave = () => {
    console.log('Saving workflow:', { nodes, edges, agentName })
    toast.success('Agent saved successfully!')
    navigate('/agents')
  }
  
  const handleTest = () => {
    toast.success('Running test execution...')
  }
  
  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col -m-8">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-white/5 bg-dark-900/50">
        <div className="flex items-center gap-4">
          <input
            type="text"
            value={agentName}
            onChange={(e) => setAgentName(e.target.value)}
            className="font-display font-bold text-xl bg-transparent border-none focus:outline-none text-white"
          />
          <span className="text-gray-500">•</span>
          <span className="text-gray-400 text-sm">Workflow Editor</span>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleTest}
            className="btn-secondary flex items-center gap-2"
          >
            <Play className="w-4 h-4" />
            Test
          </button>
          <button
            onClick={handleSave}
            className="btn-primary flex items-center gap-2"
          >
            <Save className="w-4 h-4" />
            Save Agent
          </button>
        </div>
      </div>
      
      <div className="flex-1 flex">
        {/* Node Palette */}
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          className="w-64 border-r border-white/5 bg-dark-900/50 overflow-y-auto"
        >
          <div className="p-4">
            <div className="flex items-center gap-2 mb-4">
              <Plus className="w-5 h-5 text-neon-cyan" />
              <h3 className="font-display font-semibold text-white">Add Nodes</h3>
            </div>
            
            {/* Category tabs */}
            <div className="flex flex-wrap gap-2 mb-4">
              {nodeCategories.map((cat, i) => (
                <button
                  key={i}
                  onClick={() => setSelectedCategory(i)}
                  className={`p-2 rounded-lg transition-colors ${
                    selectedCategory === i
                      ? 'bg-neon-cyan/20 text-neon-cyan'
                      : 'text-gray-400 hover:text-white hover:bg-white/5'
                  }`}
                  title={cat.name}
                >
                  <cat.icon className="w-5 h-5" />
                </button>
              ))}
            </div>
            
            {/* Nodes list */}
            <div className="space-y-2">
              <div className="text-xs text-gray-500 uppercase tracking-wider mb-2">
                {nodeCategories[selectedCategory].name}
              </div>
              {nodeCategories[selectedCategory].nodes.map((node) => (
                <button
                  key={node.type}
                  onClick={() => addNode(node.type, node.label)}
                  className="w-full text-left p-3 rounded-lg bg-dark-800/50 hover:bg-dark-700/50 transition-colors group"
                >
                  <div className="font-medium text-white group-hover:text-neon-cyan transition-colors">
                    {node.label}
                  </div>
                  <div className="text-xs text-gray-500">{node.description}</div>
                </button>
              ))}
            </div>
          </div>
          
          {/* AI Assistant */}
          <div className="p-4 border-t border-white/5">
            <button
              onClick={() => navigate('/vibe')}
              className="w-full p-4 rounded-xl bg-gradient-to-br from-neon-purple/20 to-neon-pink/20 border border-neon-purple/30 hover:border-neon-purple/50 transition-colors group"
            >
              <Sparkles className="w-6 h-6 text-neon-purple mb-2 group-hover:animate-pulse" />
              <div className="font-medium text-white">Vibe Coding</div>
              <div className="text-xs text-gray-400 mt-1">
                Describe your strategy and let AI build it
              </div>
            </button>
          </div>
        </motion.div>
        
        {/* Canvas */}
        <div className="flex-1 relative">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            nodeTypes={nodeTypes}
            fitView
            className="bg-dark-950"
          >
            <Background color="#1a1a2e" gap={20} />
            <Controls className="bg-dark-800 border border-white/10 rounded-lg" />
            <MiniMap 
              nodeColor="#00f5ff"
              maskColor="rgba(0, 0, 0, 0.8)"
              className="bg-dark-800 border border-white/10 rounded-lg"
            />
          </ReactFlow>
          
          {/* Empty state */}
          {nodes.length === 0 && (
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
              <div className="text-center">
                <div className="w-16 h-16 rounded-xl bg-neon-cyan/10 flex items-center justify-center mx-auto mb-4">
                  <Plus className="w-8 h-8 text-neon-cyan" />
                </div>
                <h3 className="font-display font-semibold text-xl text-white mb-2">
                  Start Building
                </h3>
                <p className="text-gray-400">
                  Drag nodes from the palette to create your workflow
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

