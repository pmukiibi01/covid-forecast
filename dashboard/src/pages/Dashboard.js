import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Statistic, Alert, Spin } from 'antd';
import { 
  UserOutlined, 
  HeartOutlined, 
  AlertOutlined, 
  RiseOutlined 
} from '@ant-design/icons';
import CasesChart from '../components/CasesChart';
import AlertsList from '../components/AlertsList';
import { apiService } from '../services/api';

const Dashboard = () => {
  const [loading, setLoading] = useState(true);
  const [dashboardData, setDashboardData] = useState(null);
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    fetchDashboardData();
    fetchAlerts();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const data = await apiService.getDashboardData();
      setDashboardData(data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAlerts = async () => {
    try {
      const data = await apiService.getActiveAlerts();
      setAlerts(data);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  };

  if (loading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />;
  }

  return (
    <div>
      <h1>COVID-19 Surveillance Dashboard</h1>
      
      {/* Key Statistics */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="Total Cases"
              value={dashboardData?.total_cases || 0}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Active Cases"
              value={dashboardData?.active_cases || 0}
              prefix={<HeartOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Deaths"
              value={dashboardData?.deaths || 0}
              prefix={<AlertOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Recovery Rate"
              value={dashboardData?.recovery_rate || 0}
              suffix="%"
              prefix={<RiseOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Charts and Alerts */}
      <Row gutter={16}>
        <Col span={16}>
          <Card title="Daily Cases Trend" className="dashboard-card">
            <CasesChart />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Active Alerts" className="dashboard-card">
            <AlertsList alerts={alerts} />
          </Card>
        </Col>
      </Row>

      {/* Additional Information */}
      <Row gutter={16} style={{ marginTop: 24 }}>
        <Col span={24}>
          <Alert
            message="System Status"
            description="All systems operational. Last updated: {new Date().toLocaleString()}"
            type="success"
            showIcon
          />
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;