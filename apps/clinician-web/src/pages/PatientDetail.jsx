import React, { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import axios from 'axios'
import { ArrowLeft, Calendar, Thermometer, AlertCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
import { format } from 'date-fns'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function PatientDetail() {
  const { id } = useParams()
  const [episode, setEpisode] = useState(null)
  const [submissions, setSubmissions] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [id])

  const fetchData = async () => {
    try {
      const episodeRes = await axios.get(`${API_URL}/episodes/${id}`)
      setEpisode(episodeRes.data)
      // In a real app, you'd fetch submissions for this episode
      setSubmissions([])
    } catch (error) {
      console.error('Failed to fetch episode:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>
  }

  if (!episode) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Episode not found</p>
        <Link to="/" className="text-primary-600 hover:text-primary-700 mt-4 inline-block">
          Back to Dashboard
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link
        to="/"
        className="inline-flex items-center text-gray-600 hover:text-gray-900"
      >
        <ArrowLeft className="w-4 h-4 mr-2" />
        Back to Dashboard
      </Link>

      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Episode Details</h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="text-sm font-medium text-gray-700">Procedure Type</label>
            <p className="mt-1 text-gray-900">{episode.procedure_type}</p>
          </div>
          
          <div>
            <label className="text-sm font-medium text-gray-700">Surgery Date</label>
            <p className="mt-1 text-gray-900">
              {format(new Date(episode.surgery_date), 'MMMM d, yyyy')}
            </p>
          </div>
          
          <div>
            <label className="text-sm font-medium text-gray-700">Status</label>
            <p className="mt-1">
              <span className="badge-green">Active</span>
            </p>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Wound Timeline</h2>
        {submissions.length === 0 ? (
          <div className="text-center py-12 text-gray-600">
            <p>No submissions yet</p>
            <p className="text-sm mt-2">Patient check-ins will appear here</p>
          </div>
        ) : (
          <div className="space-y-4">
            {submissions.map((submission) => (
              <div key={submission.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <p className="font-medium text-gray-900">
                    {format(new Date(submission.captured_at), 'MMM d, yyyy h:mm a')}
                  </p>
                  <span className="badge-green">Processed</span>
                </div>
                <div className="grid grid-cols-3 gap-4 mt-4">
                  {submission.temperature && (
                    <div className="flex items-center space-x-2">
                      <Thermometer className="w-4 h-4 text-gray-600" />
                      <span className="text-sm text-gray-700">
                        {submission.temperature}°C
                      </span>
                    </div>
                  )}
                  {submission.pain_score !== null && (
                    <div className="flex items-center space-x-2">
                      <AlertCircle className="w-4 h-4 text-gray-600" />
                      <span className="text-sm text-gray-700">
                        Pain: {submission.pain_score}/10
                      </span>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default PatientDetail
