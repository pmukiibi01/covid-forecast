import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Select, 
  Button, 
  Row, 
  Col, 
  Table, 
  message,
  Spin,
  Tabs
} from 'antd';
import { 
  BarChartOutlined, 
  PlayCircleOutlined,
  CheckCircleOutlined 
} from '@ant-design/icons';
import ForecastChart from '../components/ForecastChart';
import ModelPerformance from '../components/ModelPerformance';
import { apiService } from '../services/api';

const { Option } = Select;
const { TabPane } = Tabs;

const Forecasting = () => {
  const [loading, setLoading] = useState(false);
  const [models, setModels] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [performance, setPerformance] = useState([]);
  const [selectedModel, setSelectedModel] = useState('prophet');
  const [selectedDistrict, setSelectedDistrict] = useState('Kampala');
  const [forecastHorizon, setForecastHorizon] = useState(14);

  useEffect(() => {
    fetchModels();
    fetchPredictions();
    fetchPerformance();
  }, []);

  const fetchModels = async () => {
    try {
      const data = await apiService.getAvailableModels();
      setModels(data.models || []);
    } catch (error) {
      console.error('Error fetching models:', error);
    }
  };

  const fetchPredictions = async () => {
    try {
      const data = await apiService.getPredictions({
        model_name: selectedModel,
        district: selectedDistrict
      });
      setPredictions(data.predictions || []);
    } catch (error) {
      console.error('Error fetching predictions:', error);
    }
  };

  const fetchPerformance = async () => {
    try {
      const data = await apiService.getModelPerformance({
        model_name: selectedModel,
        district: selectedDistrict
      });
      setPerformance(data.performance || []);
    } catch (error) {
      console.error('Error fetching performance:', error);
    }
  };

  const generatePrediction = async () => {
    setLoading(true);
    try {
      await apiService.generatePrediction({
        model_name: selectedModel,
        district: selectedDistrict,
        forecast_horizon: forecastHorizon
      });
      message.success('Prediction task started successfully');
      // Refresh predictions after a delay
      setTimeout(() => {
        fetchPredictions();
      }, 2000);
    } catch (error) {
      message.error('Error starting prediction task');
      console.error('Error generating prediction:', error);
    } finally {
      setLoading(false);
    }
  };

  const trainModel = async () => {
    setLoading(true);
    try {
      await apiService.trainModel({
        model_name: selectedModel,
        district: selectedDistrict
      });
      message.success('Model training started successfully');
    } catch (error) {
      message.error('Error starting model training');
      console.error('Error training model:', error);
    } finally {
      setLoading(false);
    }
  };

  const predictionColumns = [
    {
      title: 'Date',
      dataIndex: 'prediction_date',
      key: 'prediction_date',
    },
    {
      title: 'Predicted Cases',
      dataIndex: 'predicted_cases',
      key: 'predicted_cases',
    },
    {
      title: 'Confidence Lower',
      dataIndex: 'confidence_lower',
      key: 'confidence_lower',
    },
    {
      title: 'Confidence Upper',
      dataIndex: 'confidence_upper',
      key: 'confidence_upper',
    },
    {
      title: 'Model',
      dataIndex: 'model_name',
      key: 'model_name',
    },
  ];

  const performanceColumns = [
    {
      title: 'Model',
      dataIndex: 'model_name',
      key: 'model_name',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'MAE',
      dataIndex: 'mae',
      key: 'mae',
      render: (value) => value ? value.toFixed(4) : 'N/A',
    },
    {
      title: 'RMSE',
      dataIndex: 'rmse',
      key: 'rmse',
      render: (value) => value ? value.toFixed(4) : 'N/A',
    },
    {
      title: 'MAPE',
      dataIndex: 'mape',
      key: 'mape',
      render: (value) => value ? `${value.toFixed(2)}%` : 'N/A',
    },
    {
      title: 'R² Score',
      dataIndex: 'r2_score',
      key: 'r2_score',
      render: (value) => value ? value.toFixed(4) : 'N/A',
    },
  ];

  return (
    <div>
      <h1>Forecasting</h1>
      
      {/* Controls */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={16} align="middle">
          <Col span={6}>
            <Select
              placeholder="Select Model"
              style={{ width: '100%' }}
              value={selectedModel}
              onChange={setSelectedModel}
            >
              {models.map(model => (
                <Option key={model.name} value={model.name}>
                  {model.name} - {model.description}
                </Option>
              ))}
            </Select>
          </Col>
          <Col span={6}>
            <Select
              placeholder="Select District"
              style={{ width: '100%' }}
              value={selectedDistrict}
              onChange={setSelectedDistrict}
            >
              <Option value="Kampala">Kampala</Option>
              <Option value="Wakiso">Wakiso</Option>
              <Option value="Mukono">Mukono</Option>
              <Option value="Jinja">Jinja</Option>
            </Select>
          </Col>
          <Col span={6}>
            <Select
              placeholder="Forecast Horizon"
              style={{ width: '100%' }}
              value={forecastHorizon}
              onChange={setForecastHorizon}
            >
              <Option value={7}>7 days</Option>
              <Option value={14}>14 days</Option>
              <Option value={30}>30 days</Option>
            </Select>
          </Col>
          <Col span={6}>
            <Button 
              type="primary" 
              icon={<PlayCircleOutlined />}
              onClick={generatePrediction}
              loading={loading}
            >
              Generate Prediction
            </Button>
            <Button 
              style={{ marginLeft: 8 }}
              icon={<CheckCircleOutlined />}
              onClick={trainModel}
              loading={loading}
            >
              Train Model
            </Button>
          </Col>
        </Row>
      </Card>

      {/* Content Tabs */}
      <Tabs defaultActiveKey="predictions">
        <TabPane tab="Predictions" key="predictions">
          <Row gutter={16}>
            <Col span={16}>
              <Card title="Forecast Chart">
                <ForecastChart 
                  predictions={predictions}
                  model={selectedModel}
                  district={selectedDistrict}
                />
              </Card>
            </Col>
            <Col span={8}>
              <Card title="Latest Predictions">
                <Table
                  columns={predictionColumns}
                  dataSource={predictions.slice(0, 10)}
                  loading={loading}
                  rowKey="id"
                  pagination={false}
                  size="small"
                />
              </Card>
            </Col>
          </Row>
        </TabPane>
        
        <TabPane tab="Performance" key="performance">
          <Card title="Model Performance">
            <ModelPerformance 
              performance={performance}
              model={selectedModel}
              district={selectedDistrict}
            />
            <Table
              columns={performanceColumns}
              dataSource={performance}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </TabPane>
        
        <TabPane tab="All Predictions" key="all">
          <Card title="All Predictions">
            <Table
              columns={predictionColumns}
              dataSource={predictions}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 20 }}
            />
          </Card>
        </TabPane>
      </Tabs>
    </div>
  );
};

export default Forecasting;