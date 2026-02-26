import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import { AlertTriangle, ArrowRight, Filter } from 'lucide-react'
import { format } from 'date-fns'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function Alerts() {
  const [alerts, setAlerts] = useState([])
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchAlerts()
  }, [filter])

  const fetchAlerts = async () => {
    try {
      const url = filter === 'all' 
        ? `${API_URL}/alerts`
        : `${API_URL}/alerts?tier=${filter}`
      const response = await axios.get(url)
      setAlerts(response.data || [])
    } catch (error) {
      console.error('Failed to fetch alerts:', error)
    } finally {
      setLoading(false)
    }
  }

  const getTierBadge = (tier) => {
    if (tier === 'red') return 'badge-red'
    if (tier === 'amber') return 'badge-amber'
    return 'badge-green'
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Alerts</h1>
          <p className="text-gray-600 mt-2">Monitor and respond to patient alerts</p>
        </div>
        
        <div className="flex items-center space-x-2">
          <Filter className="w-5 h-5 text-gray-600" />
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="all">All Alerts</option>
            <option value="red">High Risk</option>
            <option value="amber">Moderate Risk</option>
          </select>
        </div>
      </div>

      <div className="card">
        {alerts.length === 0 ? (
          <div className="text-center py-12">
            <AlertTriangle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">No alerts at this time</p>
          </div>
        ) : (
          <div className="space-y-4">
            {alerts.map((alert) => (
              <div
                key={alert.id}
                className={`p-6 rounded-lg border-2 ${
                  alert.tier === 'red'
                    ? 'bg-danger-50 border-danger-200'
                    : 'bg-warning-50 border-warning-200'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4 flex-1">
                    <div className={`p-3 rounded-lg ${
                      alert.tier === 'red' ? 'bg-danger-100' : 'bg-warning-100'
                    }`}>
                      <AlertTriangle className={`w-6 h-6 ${
                        alert.tier === 'red' ? 'text-danger-600' : 'text-warning-600'
                      }`} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center space-x-3 mb-2">
                        <span className={getTierBadge(alert.tier)}>
                          {alert.tier.toUpperCase()}
                        </span>
                        <span className="text-sm text-gray-600">
                          Episode #{alert.episode_id}
                        </span>
                      </div>
                      {alert.message && (
                        <p className="text-gray-900 font-medium mb-2">{alert.message}</p>
                      )}
                      <p className="text-sm text-gray-600">
                        {format(new Date(alert.created_at), 'MMMM d, yyyy h:mm a')}
                      </p>
                      {alert.acknowledged_at && (
                        <p className="text-sm text-success-600 mt-2">
                          Acknowledged
                        </p>
                      )}
                    </div>
                  </div>
                  <Link
                    to={`/patients/${alert.episode_id}`}
                    className="text-primary-600 hover:text-primary-700"
                  >
                    <ArrowRight className="w-5 h-5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Alerts
