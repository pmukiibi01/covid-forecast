import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Table, 
  Button, 
  Tag, 
  Select, 
  Row, 
  Col, 
  Statistic,
  Alert,
  Modal,
  Form,
  Input,
  InputNumber,
  message
} from 'antd';
import { 
  AlertOutlined, 
  PlusOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined
} from '@ant-design/icons';
import { apiService } from '../services/api';

const { Option } = Select;
const { TextArea } = Input;

const Response = () => {
  const [loading, setLoading] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [allocations, setAllocations] = useState([]);
  const [dashboardData, setDashboardData] = useState(null);
  const [selectedDistrict, setSelectedDistrict] = useState(null);
  const [alertModalVisible, setAlertModalVisible] = useState(false);
  const [allocationModalVisible, setAllocationModalVisible] = useState(false);
  const [alertForm] = Form.useForm();
  const [allocationForm] = Form.useForm();

  useEffect(() => {
    fetchResponseData();
  }, [selectedDistrict]);

  const fetchResponseData = async () => {
    setLoading(true);
    try {
      const params = {};
      if (selectedDistrict) params.district = selectedDistrict;

      const [alertsData, allocationsData, dashboardData] = await Promise.all([
        apiService.getAlerts(params),
        apiService.getResourceAllocations(params),
        apiService.getResponseDashboard(params)
      ]);

      setAlerts(alertsData.alerts || []);
      setAllocations(allocationsData.allocations || []);
      setDashboardData(dashboardData);
    } catch (error) {
      console.error('Error fetching response data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateAlert = async (values) => {
    try {
      await apiService.createAlert({
        district: values.district,
        alert_type: values.alert_type,
        severity: values.severity,
        message: values.message,
        threshold_value: values.threshold_value,
        current_value: values.current_value
      });
      message.success('Alert created successfully');
      setAlertModalVisible(false);
      alertForm.resetFields();
      fetchResponseData();
    } catch (error) {
      message.error('Error creating alert');
      console.error('Error creating alert:', error);
    }
  };

  const handleCreateAllocation = async (values) => {
    try {
      await apiService.createResourceAllocation({
        district: values.district,
        resource_type: values.resource_type,
        quantity: values.quantity,
        allocation_date: values.allocation_date
      });
      message.success('Resource allocation created successfully');
      setAllocationModalVisible(false);
      allocationForm.resetFields();
      fetchResponseData();
    } catch (error) {
      message.error('Error creating resource allocation');
      console.error('Error creating allocation:', error);
    }
  };

  const handleResolveAlert = async (alertId) => {
    try {
      await apiService.resolveAlert(alertId);
      message.success('Alert resolved successfully');
      fetchResponseData();
    } catch (error) {
      message.error('Error resolving alert');
      console.error('Error resolving alert:', error);
    }
  };

  const handleApproveAllocation = async (allocationId) => {
    try {
      await apiService.approveAllocation(allocationId);
      message.success('Resource allocation approved successfully');
      fetchResponseData();
    } catch (error) {
      message.error('Error approving allocation');
      console.error('Error approving allocation:', error);
    }
  };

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
      case 'pending': return 'orange';
      case 'approved': return 'green';
      default: return 'default';
    }
  };

  const alertColumns = [
    {
      title: 'Alert ID',
      dataIndex: 'alert_id',
      key: 'alert_id',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'Type',
      dataIndex: 'alert_type',
      key: 'alert_type',
    },
    {
      title: 'Severity',
      dataIndex: 'severity',
      key: 'severity',
      render: (severity) => (
        <Tag color={getSeverityColor(severity)}>
          {severity.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Message',
      dataIndex: 'message',
      key: 'message',
      ellipsis: true,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Tag color={getStatusColor(status)}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Created',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => new Date(date).toLocaleDateString(),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        record.status === 'active' && (
          <Button
            type="link"
            icon={<CheckCircleOutlined />}
            onClick={() => handleResolveAlert(record.alert_id)}
          >
            Resolve
          </Button>
        )
      ),
    },
  ];

  const allocationColumns = [
    {
      title: 'Allocation ID',
      dataIndex: 'allocation_id',
      key: 'allocation_id',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'Resource Type',
      dataIndex: 'resource_type',
      key: 'resource_type',
    },
    {
      title: 'Quantity',
      dataIndex: 'quantity',
      key: 'quantity',
    },
    {
      title: 'Date',
      dataIndex: 'allocation_date',
      key: 'allocation_date',
      render: (date) => new Date(date).toLocaleDateString(),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Tag color={getStatusColor(status)}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        record.status === 'pending' && (
          <Button
            type="link"
            icon={<CheckCircleOutlined />}
            onClick={() => handleApproveAllocation(record.allocation_id)}
          >
            Approve
          </Button>
        )
      ),
    },
  ];

  return (
    <div>
      <h1>Response Coordination</h1>
      
      {/* Filters */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={16} align="middle">
          <Col span={8}>
            <Select
              placeholder="Select District"
              style={{ width: '100%' }}
              allowClear
              onChange={setSelectedDistrict}
            >
              <Option value="Kampala">Kampala</Option>
              <Option value="Wakiso">Wakiso</Option>
              <Option value="Mukono">Mukono</Option>
              <Option value="Jinja">Jinja</Option>
            </Select>
          </Col>
          <Col span={8}>
            <Button 
              type="primary" 
              icon={<PlusOutlined />}
              onClick={() => setAlertModalVisible(true)}
            >
              Create Alert
            </Button>
            <Button 
              style={{ marginLeft: 8 }}
              icon={<PlusOutlined />}
              onClick={() => setAllocationModalVisible(true)}
            >
              Create Allocation
            </Button>
          </Col>
        </Row>
      </Card>

      {/* Summary Statistics */}
      {dashboardData && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="Active Alerts"
                value={dashboardData.summary?.active_alerts || 0}
                prefix={<AlertOutlined />}
                valueStyle={{ color: '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="Pending Allocations"
                value={dashboardData.summary?.pending_allocations || 0}
                prefix={<AlertOutlined />}
                valueStyle={{ color: '#faad14' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="Critical Alerts"
                value={dashboardData.alert_severity_breakdown?.critical || 0}
                prefix={<AlertOutlined />}
                valueStyle={{ color: '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="High Alerts"
                value={dashboardData.alert_severity_breakdown?.high || 0}
                prefix={<AlertOutlined />}
                valueStyle={{ color: '#ff7a45' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* Alerts and Allocations */}
      <Row gutter={16}>
        <Col span={12}>
          <Card title="Active Alerts" extra={
            <Button 
              type="link" 
              onClick={() => setAlertModalVisible(true)}
            >
              Create Alert
            </Button>
          }>
            <Table
              columns={alertColumns}
              dataSource={alerts.filter(alert => alert.status === 'active')}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="Resource Allocations" extra={
            <Button 
              type="link" 
              onClick={() => setAllocationModalVisible(true)}
            >
              Create Allocation
            </Button>
          }>
            <Table
              columns={allocationColumns}
              dataSource={allocations}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </Col>
      </Row>

      {/* Create Alert Modal */}
      <Modal
        title="Create Alert"
        open={alertModalVisible}
        onCancel={() => setAlertModalVisible(false)}
        onOk={() => alertForm.submit()}
      >
        <Form
          form={alertForm}
          layout="vertical"
          onFinish={handleCreateAlert}
        >
          <Form.Item
            name="district"
            label="District"
            rules={[{ required: true }]}
          >
            <Select placeholder="Select District">
              <Option value="Kampala">Kampala</Option>
              <Option value="Wakiso">Wakiso</Option>
              <Option value="Mukono">Mukono</Option>
              <Option value="Jinja">Jinja</Option>
            </Select>
          </Form.Item>
          <Form.Item
            name="alert_type"
            label="Alert Type"
            rules={[{ required: true }]}
          >
            <Input placeholder="e.g., daily_cases, bed_occupancy" />
          </Form.Item>
          <Form.Item
            name="severity"
            label="Severity"
            rules={[{ required: true }]}
          >
            <Select placeholder="Select Severity">
              <Option value="low">Low</Option>
              <Option value="medium">Medium</Option>
              <Option value="high">High</Option>
              <Option value="critical">Critical</Option>
            </Select>
          </Form.Item>
          <Form.Item
            name="message"
            label="Message"
            rules={[{ required: true }]}
          >
            <TextArea rows={3} placeholder="Alert message" />
          </Form.Item>
          <Form.Item
            name="threshold_value"
            label="Threshold Value"
            rules={[{ required: true }]}
          >
            <InputNumber style={{ width: '100%' }} placeholder="Threshold value" />
          </Form.Item>
          <Form.Item
            name="current_value"
            label="Current Value"
            rules={[{ required: true }]}
          >
            <InputNumber style={{ width: '100%' }} placeholder="Current value" />
          </Form.Item>
        </Form>
      </Modal>

      {/* Create Allocation Modal */}
      <Modal
        title="Create Resource Allocation"
        open={allocationModalVisible}
        onCancel={() => setAllocationModalVisible(false)}
        onOk={() => allocationForm.submit()}
      >
        <Form
          form={allocationForm}
          layout="vertical"
          onFinish={handleCreateAllocation}
        >
          <Form.Item
            name="district"
            label="District"
            rules={[{ required: true }]}
          >
            <Select placeholder="Select District">
              <Option value="Kampala">Kampala</Option>
              <Option value="Wakiso">Wakiso</Option>
              <Option value="Mukono">Mukono</Option>
              <Option value="Jinja">Jinja</Option>
            </Select>
          </Form.Item>
          <Form.Item
            name="resource_type"
            label="Resource Type"
            rules={[{ required: true }]}
          >
            <Input placeholder="e.g., oxygen, beds, staff" />
          </Form.Item>
          <Form.Item
            name="quantity"
            label="Quantity"
            rules={[{ required: true }]}
          >
            <InputNumber style={{ width: '100%' }} placeholder="Quantity" />
          </Form.Item>
          <Form.Item
            name="allocation_date"
            label="Allocation Date"
            rules={[{ required: true }]}
          >
            <Input type="date" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Response;