import React from 'react';
import { Card, Row, Col, Statistic, Progress } from 'antd';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ModelPerformance = ({ performance = [], model, district }) => {
  if (!performance.length) {
    return (
      <div style={{ 
        height: 200, 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        color: '#999'
      }}>
        No performance data available
      </div>
    );
  }

  // Calculate average metrics
  const avgMetrics = performance.reduce((acc, perf) => {
    acc.mae += perf.mae || 0;
    acc.rmse += perf.rmse || 0;
    acc.mape += perf.mape || 0;
    acc.r2_score += perf.r2_score || 0;
    return acc;
  }, { mae: 0, rmse: 0, mape: 0, r2_score: 0 });

  const count = performance.length;
  const avgMae = avgMetrics.mae / count;
  const avgRmse = avgMetrics.rmse / count;
  const avgMape = avgMetrics.mape / count;
  const avgR2 = avgMetrics.r2_score / count;

  // Prepare chart data
  const chartData = performance.map(perf => ({
    date: new Date(perf.evaluation_date).toLocaleDateString(),
    mae: perf.mae || 0,
    rmse: perf.rmse || 0,
    mape: perf.mape || 0,
    r2_score: (perf.r2_score || 0) * 100 // Convert to percentage for display
  }));

  return (
    <div>
      {/* Summary Statistics */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="Average MAE"
              value={avgMae.toFixed(4)}
              valueStyle={{ color: avgMae < 10 ? '#52c41a' : '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Average RMSE"
              value={avgRmse.toFixed(4)}
              valueStyle={{ color: avgRmse < 15 ? '#52c41a' : '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Average MAPE"
              value={`${avgMape.toFixed(2)}%`}
              valueStyle={{ color: avgMape < 20 ? '#52c41a' : '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Average R²"
              value={avgR2.toFixed(4)}
              valueStyle={{ color: avgR2 > 0.7 ? '#52c41a' : '#ff4d4f' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Performance Chart */}
      <Card title="Performance Over Time">
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="mae" fill="#1890ff" name="MAE" />
            <Bar dataKey="rmse" fill="#52c41a" name="RMSE" />
            <Bar dataKey="mape" fill="#faad14" name="MAPE (%)" />
            <Bar dataKey="r2_score" fill="#ff4d4f" name="R² (%)" />
          </BarChart>
        </ResponsiveContainer>
      </Card>

      {/* Model Quality Indicators */}
      <Row gutter={16} style={{ marginTop: 24 }}>
        <Col span={8}>
          <Card title="Model Quality">
            <Progress
              percent={Math.min(100, Math.max(0, (1 - avgMape / 100) * 100))}
              status={avgMape < 20 ? 'success' : avgMape < 40 ? 'normal' : 'exception'}
              format={(percent) => `${percent.toFixed(1)}% Quality`}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Accuracy">
            <Progress
              percent={Math.min(100, Math.max(0, avgR2 * 100))}
              status={avgR2 > 0.7 ? 'success' : avgR2 > 0.5 ? 'normal' : 'exception'}
              format={(percent) => `${percent.toFixed(1)}% Accuracy`}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Reliability">
            <Progress
              percent={Math.min(100, Math.max(0, (1 - avgMae / 50) * 100))}
              status={avgMae < 10 ? 'success' : avgMae < 25 ? 'normal' : 'exception'}
              format={(percent) => `${percent.toFixed(1)}% Reliable`}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default ModelPerformance;