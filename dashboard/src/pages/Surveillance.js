import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Table, 
  Select, 
  DatePicker, 
  Row, 
  Col, 
  Statistic,
  Tabs 
} from 'antd';
import { 
  UserOutlined, 
  HeartOutlined, 
  AlertOutlined 
} from '@ant-design/icons';
import CasesChart from '../components/CasesChart';
import VaccinationChart from '../components/VaccinationChart';
import { apiService } from '../services/api';
import moment from 'moment';

const { Option } = Select;
const { RangePicker } = DatePicker;
const { TabPane } = Tabs;

const Surveillance = () => {
  const [loading, setLoading] = useState(false);
  const [cases, setCases] = useState([]);
  const [vaccinationData, setVaccinationData] = useState([]);
  const [facilityData, setFacilityData] = useState([]);
  const [selectedDistrict, setSelectedDistrict] = useState(null);
  const [dateRange, setDateRange] = useState(null);

  useEffect(() => {
    fetchSurveillanceData();
  }, [selectedDistrict, dateRange]);

  const fetchSurveillanceData = async () => {
    setLoading(true);
    try {
      const params = {};
      if (selectedDistrict) params.district = selectedDistrict;
      if (dateRange) {
        params.start_date = dateRange[0].format('YYYY-MM-DD');
        params.end_date = dateRange[1].format('YYYY-MM-DD');
      }

      const [casesData, vaccinationData, facilityData] = await Promise.all([
        apiService.getCases(params),
        apiService.getVaccinationData(params),
        apiService.getFacilityCapacity(params)
      ]);

      setCases(casesData.cases || []);
      setVaccinationData(vaccinationData.vaccinations || []);
      setFacilityData(facilityData.facilities || []);
    } catch (error) {
      console.error('Error fetching surveillance data:', error);
    } finally {
      setLoading(false);
    }
  };

  const caseColumns = [
    {
      title: 'Case ID',
      dataIndex: 'case_id',
      key: 'case_id',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'Age Group',
      dataIndex: 'age_group',
      key: 'age_group',
    },
    {
      title: 'Gender',
      dataIndex: 'gender',
      key: 'gender',
    },
    {
      title: 'Test Result',
      dataIndex: 'test_result',
      key: 'test_result',
      render: (result) => (
        <span style={{ 
          color: result === 'positive' ? '#ff4d4f' : '#52c41a' 
        }}>
          {result}
        </span>
      ),
    },
    {
      title: 'Report Date',
      dataIndex: 'report_date',
      key: 'report_date',
      render: (date) => moment(date).format('YYYY-MM-DD'),
    },
  ];

  const vaccinationColumns = [
    {
      title: 'Vaccine ID',
      dataIndex: 'vaccine_id',
      key: 'vaccine_id',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'Vaccine Type',
      dataIndex: 'vaccine_type',
      key: 'vaccine_type',
    },
    {
      title: 'Dose Number',
      dataIndex: 'dose_number',
      key: 'dose_number',
    },
    {
      title: 'Vaccination Date',
      dataIndex: 'vaccination_date',
      key: 'vaccination_date',
      render: (date) => moment(date).format('YYYY-MM-DD'),
    },
  ];

  const facilityColumns = [
    {
      title: 'Facility Name',
      dataIndex: 'facility_name',
      key: 'facility_name',
    },
    {
      title: 'District',
      dataIndex: 'district',
      key: 'district',
    },
    {
      title: 'Total Beds',
      dataIndex: 'total_beds',
      key: 'total_beds',
    },
    {
      title: 'Occupied Beds',
      dataIndex: 'occupied_beds',
      key: 'occupied_beds',
    },
    {
      title: 'ICU Beds',
      dataIndex: 'icu_beds',
      key: 'icu_beds',
    },
    {
      title: 'Occupancy Rate',
      dataIndex: 'bed_occupancy_rate',
      key: 'bed_occupancy_rate',
      render: (rate) => rate ? `${rate.toFixed(1)}%` : 'N/A',
    },
  ];

  return (
    <div>
      <h1>Surveillance Data</h1>
      
      {/* Filters */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={16}>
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
            <RangePicker
              style={{ width: '100%' }}
              onChange={setDateRange}
            />
          </Col>
        </Row>
      </Card>

      {/* Summary Statistics */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="Total Cases"
              value={cases.length}
              prefix={<UserOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="Vaccinations"
              value={vaccinationData.length}
              prefix={<HeartOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="Facilities"
              value={facilityData.length}
              prefix={<AlertOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* Data Tabs */}
      <Tabs defaultActiveKey="cases">
        <TabPane tab="Cases" key="cases">
          <Card title="Case Reports">
            <Table
              columns={caseColumns}
              dataSource={cases}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </TabPane>
        
        <TabPane tab="Vaccination" key="vaccination">
          <Card title="Vaccination Records">
            <Table
              columns={vaccinationColumns}
              dataSource={vaccinationData}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </TabPane>
        
        <TabPane tab="Facility Capacity" key="facility">
          <Card title="Facility Capacity">
            <Table
              columns={facilityColumns}
              dataSource={facilityData}
              loading={loading}
              rowKey="id"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </TabPane>
        
        <TabPane tab="Charts" key="charts">
          <Row gutter={16}>
            <Col span={12}>
              <Card title="Cases Trend">
                <CasesChart />
              </Card>
            </Col>
            <Col span={12}>
              <Card title="Vaccination Trend">
                <VaccinationChart />
              </Card>
            </Col>
          </Row>
        </TabPane>
      </Tabs>
    </div>
  );
};

export default Surveillance;