import { useState } from 'react'
import { Settings as SettingsIcon, Key, Bell, Shield, CreditCard } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuthStore } from '../store/auth'

export default function Settings() {
  const user = useAuthStore((state) => state.user)
  const [activeTab, setActiveTab] = useState('profile')
  
  const tabs = [
    { id: 'profile', label: 'Profile', icon: SettingsIcon },
    { id: 'api-keys', label: 'API Keys', icon: Key },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'billing', label: 'Billing', icon: CreditCard },
  ]
  
  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display font-bold text-3xl text-white mb-2">Settings</h1>
        <p className="text-gray-400">Manage your account and preferences</p>
      </div>
      
      <div className="flex gap-8">
        {/* Sidebar */}
        <div className="w-48 space-y-1">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                activeTab === tab.id
                  ? 'bg-neon-cyan/20 text-neon-cyan'
                  : 'text-gray-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <tab.icon className="w-5 h-5" />
              {tab.label}
            </button>
          ))}
        </div>
        
        {/* Content */}
        <div className="flex-1 glass-card p-8">
          {activeTab === 'profile' && (
            <div className="space-y-6">
              <h2 className="font-display font-semibold text-xl text-white">Profile Settings</h2>
              
              <div className="grid md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Username</label>
                  <input type="text" defaultValue={user?.username} className="input-field" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Email</label>
                  <input type="email" defaultValue={user?.email} className="input-field" />
                </div>
              </div>
              
              <button onClick={() => toast.success('Profile updated!')} className="btn-primary">
                Save Changes
              </button>
            </div>
          )}
          
          {activeTab === 'api-keys' && (
            <div className="space-y-6">
              <h2 className="font-display font-semibold text-xl text-white">Exchange API Keys</h2>
              <p className="text-gray-400">Connect your exchange accounts to enable trading.</p>
              
              {['Coinbase', 'Alpaca', 'Hyperliquid'].map((exchange) => (
                <div key={exchange} className="p-4 bg-dark-800/50 rounded-lg">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-medium text-white">{exchange}</h3>
                    <span className="px-2 py-1 bg-gray-500/20 text-gray-500 rounded text-xs">
                      Not connected
                    </span>
                  </div>
                  <button className="btn-secondary text-sm">Connect {exchange}</button>
                </div>
              ))}
            </div>
          )}
          
          {activeTab === 'notifications' && (
            <div className="space-y-6">
              <h2 className="font-display font-semibold text-xl text-white">Notification Preferences</h2>
              
              {['Trade Executions', 'Agent Errors', 'Daily Reports', 'Price Alerts'].map((item) => (
                <div key={item} className="flex items-center justify-between p-4 bg-dark-800/50 rounded-lg">
                  <span className="text-white">{item}</span>
                  <input type="checkbox" defaultChecked className="rounded bg-dark-700 border-gray-600 text-neon-cyan focus:ring-neon-cyan" />
                </div>
              ))}
            </div>
          )}
          
          {activeTab === 'security' && (
            <div className="space-y-6">
              <h2 className="font-display font-semibold text-xl text-white">Security Settings</h2>
              
              <div className="p-4 bg-dark-800/50 rounded-lg">
                <h3 className="font-medium text-white mb-2">Two-Factor Authentication</h3>
                <p className="text-gray-400 text-sm mb-4">Add an extra layer of security to your account</p>
                <button className="btn-secondary">Enable 2FA</button>
              </div>
              
              <div className="p-4 bg-dark-800/50 rounded-lg">
                <h3 className="font-medium text-white mb-2">Change Password</h3>
                <button className="btn-secondary">Update Password</button>
              </div>
            </div>
          )}
          
          {activeTab === 'billing' && (
            <div className="space-y-6">
              <h2 className="font-display font-semibold text-xl text-white">Billing & Subscription</h2>
              
              <div className="p-6 bg-gradient-to-r from-neon-purple/20 to-neon-pink/20 border border-neon-purple/30 rounded-xl">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <span className="text-neon-purple font-medium">Current Plan</span>
                    <h3 className="font-display font-bold text-2xl text-white mt-1">
                      {user?.subscriptionTier === 'pro' ? 'Pro' : 'Free'}
                    </h3>
                  </div>
                  <button className="btn-primary">Upgrade</button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

