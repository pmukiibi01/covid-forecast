import React from 'react';
import { List, Tag, Typography } from 'antd';
import { AlertOutlined } from '@ant-design/icons';

const { Text } = Typography;

const AlertsList = ({ alerts = [] }) => {
  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical': return 'red';
      case 'high': return 'orange';
      case 'medium': return 'yellow';
      case 'low': return 'green';
      default: return 'default';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'red';
      case 'resolved': return 'green';
      default: return 'default';
    }
  };

  return (
    <List
      dataSource={alerts}
      renderItem={(alert) => (
        <List.Item>
          <List.Item.Meta
            avatar={<AlertOutlined />}
            title={
              <div>
                <Text strong>{alert.district}</Text>
                <Tag 
                  color={getSeverityColor(alert.severity)} 
                  style={{ marginLeft: 8 }}
                >
                  {alert.severity.toUpperCase()}
                </Tag>
                <Tag 
                  color={getStatusColor(alert.status)} 
                  style={{ marginLeft: 4 }}
                >
                  {alert.status.toUpperCase()}
                </Tag>
              </div>
            }
            description={
              <div>
                <Text type="secondary">{alert.alert_type}</Text>
                <br />
                <Text>{alert.message}</Text>
                <br />
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  {new Date(alert.created_at).toLocaleString()}
                </Text>
              </div>
            }
          />
        </List.Item>
      )}
    />
  );
};

export default AlertsList;