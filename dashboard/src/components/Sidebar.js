import React from 'react';
import { Menu } from 'antd';
import { 
  DashboardOutlined, 
  MonitorOutlined, 
  BarChartOutlined, 
  AlertOutlined 
} from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';

const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: 'Dashboard',
    },
    {
      key: '/surveillance',
      icon: <MonitorOutlined />,
      label: 'Surveillance',
    },
    {
      key: '/forecasting',
      icon: <BarChartOutlined />,
      label: 'Forecasting',
    },
    {
      key: '/response',
      icon: <AlertOutlined />,
      label: 'Response',
    },
  ];

  const handleMenuClick = ({ key }) => {
    navigate(key);
  };

  return (
    <div style={{ width: 200, background: '#001529', height: '100vh' }}>
      <div style={{ 
        padding: '16px', 
        color: 'white', 
        fontSize: '18px', 
        fontWeight: 'bold',
        borderBottom: '1px solid #1890ff'
      }}>
        COVID-19 Surveillance
      </div>
      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[location.pathname]}
        items={menuItems}
        onClick={handleMenuClick}
        style={{ borderRight: 0 }}
      />
    </div>
  );
};

export default Sidebar;