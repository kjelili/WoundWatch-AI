import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Image,
  ActivityIndicator,
} from 'react-native';
import axios from 'axios';
import { format } from 'date-fns';
import { useAuth } from '../context/AuthContext';

const API_URL = 'http://localhost:8000';

export default function TimelineScreen({ route }) {
  const { episodeId } = route.params;
  const { token } = useAuth();
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSubmissions();
  }, []);

  const loadSubmissions = async () => {
    try {
      // In a real app, you'd have an endpoint to get submissions for an episode
      // For now, we'll use a mock or the episodes endpoint
      const response = await axios.get(`${API_URL}/episodes/${episodeId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      
      // This would need to be updated with actual submissions endpoint
      setSubmissions([]);
    } catch (error) {
      console.error('Error loading submissions:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#0ea5e9" />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Healing Progress</Text>
        <Text style={styles.headerSubtitle}>
          Track your wound healing over time
        </Text>
      </View>

      {submissions.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyIcon}>📊</Text>
          <Text style={styles.emptyText}>No check-ins yet</Text>
          <Text style={styles.emptySubtext}>
            Complete your first check-in to see your healing timeline
          </Text>
        </View>
      ) : (
        <View style={styles.timeline}>
          {submissions.map((submission, index) => (
            <View key={submission.id} style={styles.timelineItem}>
              <View style={styles.timelineLine}>
                <View style={styles.timelineDot} />
                {index < submissions.length - 1 && (
                  <View style={styles.timelineConnector} />
                )}
              </View>
              <View style={styles.timelineContent}>
                <Text style={styles.timelineDate}>
                  {format(new Date(submission.captured_at), 'MMM d, yyyy h:mm a')}
                </Text>
                <View style={styles.metrics}>
                  {submission.temperature && (
                    <View style={styles.metric}>
                      <Text style={styles.metricLabel}>Temperature</Text>
                      <Text style={styles.metricValue}>
                        {submission.temperature}°C
                      </Text>
                    </View>
                  )}
                  {submission.pain_score !== null && (
                    <View style={styles.metric}>
                      <Text style={styles.metricLabel}>Pain Score</Text>
                      <Text style={styles.metricValue}>
                        {submission.pain_score}/10
                      </Text>
                    </View>
                  )}
                </View>
                {submission.inference_result && (
                  <View style={styles.aiResults}>
                    <Text style={styles.aiTitle}>AI Analysis</Text>
                    <View style={styles.aiMetrics}>
                      <View style={styles.aiMetric}>
                        <Text style={styles.aiMetricLabel}>Risk Level</Text>
                        <Text
                          style={[
                            styles.aiMetricValue,
                            submission.inference_result.tier === 'red' &&
                              styles.aiMetricValueRed,
                            submission.inference_result.tier === 'amber' &&
                              styles.aiMetricValueAmber,
                          ]}
                        >
                          {submission.inference_result.tier?.toUpperCase() || 'GREEN'}
                        </Text>
                      </View>
                    </View>
                  </View>
                )}
              </View>
            </View>
          ))}
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    backgroundColor: '#fff',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#6b7280',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 40,
    marginTop: 100,
  },
  emptyIcon: {
    fontSize: 64,
    marginBottom: 16,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#6b7280',
    textAlign: 'center',
  },
  timeline: {
    padding: 20,
  },
  timelineItem: {
    flexDirection: 'row',
    marginBottom: 24,
  },
  timelineLine: {
    width: 30,
    alignItems: 'center',
  },
  timelineDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: '#0ea5e9',
    borderWidth: 3,
    borderColor: '#fff',
  },
  timelineConnector: {
    width: 2,
    flex: 1,
    backgroundColor: '#e5e7eb',
    marginTop: 4,
  },
  timelineContent: {
    flex: 1,
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    marginLeft: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  timelineDate: {
    fontSize: 14,
    fontWeight: '600',
    color: '#6b7280',
    marginBottom: 12,
  },
  metrics: {
    flexDirection: 'row',
    gap: 16,
    marginBottom: 12,
  },
  metric: {
    flex: 1,
  },
  metricLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  metricValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  aiResults: {
    marginTop: 12,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  aiTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 8,
  },
  aiMetrics: {
    flexDirection: 'row',
    gap: 16,
  },
  aiMetric: {
    flex: 1,
  },
  aiMetricLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  aiMetricValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#16a34a',
  },
  aiMetricValueAmber: {
    color: '#f59e0b',
  },
  aiMetricValueRed: {
    color: '#dc2626',
  },
});
