import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import { 
  AlertTriangle, 
  TrendingUp, 
  Users, 
  Activity,
  ArrowRight,
  Clock
} from 'lucide-react'
import { format } from 'date-fns'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function Dashboard() {
  const [episodes, setEpisodes] = useState([])
  const [alerts, setAlerts] = useState([])
  const [stats, setStats] = useState({
    total: 0,
    highRisk: 0,
    moderateRisk: 0,
    lowRisk: 0
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      // Fetch episodes and alerts
      const [episodesRes, alertsRes] = await Promise.all([
        axios.get(`${API_URL}/episodes`),
        axios.get(`${API_URL}/alerts?tier=red`)
      ])

      setEpisodes(episodesRes.data || [])
      setAlerts(alertsRes.data || [])

      // Calculate stats
      const total = episodesRes.data?.length || 0
      const highRisk = alertsRes.data?.filter(a => a.tier === 'red').length || 0
      setStats({
        total,
        highRisk,
        moderateRisk: 0,
        lowRisk: total - highRisk
      })
    } catch (error) {
      console.error('Failed to fetch data:', error)
    } finally {
      setLoading(false)
    }
  }

  const getTierBadge = (tier) => {
    const badges = {
      red: 'badge-red',
      amber: 'badge-amber',
      green: 'badge-green'
    }
    return badges[tier] || 'badge-green'
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Monitor patient wound healing progress</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Patients</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stats.total}</p>
            </div>
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
              <Users className="w-6 h-6 text-primary-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">High Risk</p>
              <p className="text-3xl font-bold text-danger-600 mt-2">{stats.highRisk}</p>
            </div>
            <div className="w-12 h-12 bg-danger-100 rounded-lg flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-danger-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Moderate Risk</p>
              <p className="text-3xl font-bold text-warning-600 mt-2">{stats.moderateRisk}</p>
            </div>
            <div className="w-12 h-12 bg-warning-100 rounded-lg flex items-center justify-center">
              <TrendingUp className="w-6 h-6 text-warning-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Low Risk</p>
              <p className="text-3xl font-bold text-success-600 mt-2">{stats.lowRisk}</p>
            </div>
            <div className="w-12 h-12 bg-success-100 rounded-lg flex items-center justify-center">
              <Activity className="w-6 h-6 text-success-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Critical Alerts */}
      {alerts.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Critical Alerts</h2>
            <Link to="/alerts" className="text-primary-600 hover:text-primary-700 text-sm font-medium">
              View All
            </Link>
          </div>
          <div className="space-y-3">
            {alerts.slice(0, 5).map((alert) => (
              <div
                key={alert.id}
                className="flex items-center justify-between p-4 bg-danger-50 border border-danger-200 rounded-lg"
              >
                <div className="flex items-center space-x-3">
                  <AlertTriangle className="w-5 h-5 text-danger-600" />
                  <div>
                    <p className="font-medium text-gray-900">Episode #{alert.episode_id}</p>
                    <p className="text-sm text-gray-600">
                      {format(new Date(alert.created_at), 'MMM d, yyyy h:mm a')}
                    </p>
                  </div>
                </div>
                <Link
                  to={`/patients/${alert.episode_id}`}
                  className="text-primary-600 hover:text-primary-700"
                >
                  <ArrowRight className="w-5 h-5" />
                </Link>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Episodes */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Recent Episodes</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Patient</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Procedure</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Surgery Date</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Status</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Action</th>
              </tr>
            </thead>
            <tbody>
              {episodes.slice(0, 10).map((episode) => (
                <tr key={episode.id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-3 px-4">
                    <p className="font-medium text-gray-900">Patient #{episode.patient_id}</p>
                  </td>
                  <td className="py-3 px-4 text-gray-700">{episode.procedure_type}</td>
                  <td className="py-3 px-4 text-gray-700">
                    {format(new Date(episode.surgery_date), 'MMM d, yyyy')}
                  </td>
                  <td className="py-3 px-4">
                    <span className="badge-green">Active</span>
                  </td>
                  <td className="py-3 px-4">
                    <Link
                      to={`/patients/${episode.id}`}
                      className="text-primary-600 hover:text-primary-700 font-medium text-sm"
                    >
                      View Details
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
