import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { motion } from 'framer-motion'
import { Eye, EyeOff, Loader2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuthStore } from '../../store/auth'
import { api } from '../../lib/api'

interface LoginForm {
  email: string
  password: string
}

export default function Login() {
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)
  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  
  const { register, handleSubmit, formState: { errors } } = useForm<LoginForm>()
  
  const onSubmit = async (data: LoginForm) => {
    setIsLoading(true)
    
    try {
      const response = await api.post('/auth/login', {
        username: data.email,
        password: data.password,
      }, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      })
      
      const { access_token, user } = response.data
      
      login({
        id: user.id,
        email: user.email,
        username: user.username,
        fullName: user.full_name,
        isCreator: user.is_creator,
        subscriptionTier: user.subscription_tier,
      }, access_token)
      
      toast.success('Welcome back!')
      navigate('/dashboard')
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } }
      toast.error(err.response?.data?.detail || 'Login failed')
    } finally {
      setIsLoading(false)
    }
  }
  
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      <h1 className="font-display font-bold text-2xl text-white text-center mb-2">
        Welcome Back
      </h1>
      <p className="text-gray-400 text-center mb-8">
        Sign in to your account
      </p>
      
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Email or Username
          </label>
          <input
            {...register('email', { required: 'Email is required' })}
            type="text"
            className="input-field"
            placeholder="you@example.com"
          />
          {errors.email && (
            <p className="text-red-400 text-sm mt-1">{errors.email.message}</p>
          )}
        </div>
        
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Password
          </label>
          <div className="relative">
            <input
              {...register('password', { required: 'Password is required' })}
              type={showPassword ? 'text' : 'password'}
              className="input-field pr-12"
              placeholder="••••••••"
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400 hover:text-white"
            >
              {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
            </button>
          </div>
          {errors.password && (
            <p className="text-red-400 text-sm mt-1">{errors.password.message}</p>
          )}
        </div>
        
        <div className="flex items-center justify-between">
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" className="rounded border-gray-600 bg-dark-700 text-neon-cyan focus:ring-neon-cyan" />
            <span className="text-sm text-gray-400">Remember me</span>
          </label>
          <a href="#" className="text-sm text-neon-cyan hover:underline">
            Forgot password?
          </a>
        </div>
        
        <button
          type="submit"
          disabled={isLoading}
          className="w-full btn-primary flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Signing in...
            </>
          ) : (
            'Sign In'
          )}
        </button>
      </form>
      
      <div className="mt-6 text-center">
        <p className="text-gray-400">
          Don't have an account?{' '}
          <Link to="/register" className="text-neon-cyan hover:underline">
            Sign up
          </Link>
        </p>
      </div>
      
      {/* Demo mode */}
      <div className="mt-8 pt-6 border-t border-white/10">
        <p className="text-gray-500 text-sm text-center mb-4">
          Try the demo without signing up
        </p>
        <button
          onClick={() => {
            login({
              id: 'demo',
              email: 'demo@marketagent.ai',
              username: 'demo_user',
              isCreator: false,
              subscriptionTier: 'pro',
            }, 'demo_token')
            navigate('/dashboard')
          }}
          className="w-full btn-secondary"
        >
          Enter Demo Mode
        </button>
      </div>
    </motion.div>
  )
}

