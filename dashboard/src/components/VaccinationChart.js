import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Card, Spin } from 'antd';
import { apiService } from '../services/api';

const VaccinationChart = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchVaccinationData();
  }, []);

  const fetchVaccinationData = async () => {
    try {
      const response = await apiService.getVaccinationSummary();
      
      // Transform data for chart
      const chartData = [
        {
          name: 'First Dose',
          count: response.first_dose || 0,
          color: '#1890ff'
        },
        {
          name: 'Second Dose',
          count: response.second_dose || 0,
          color: '#52c41a'
        },
        {
          name: 'Booster Dose',
          count: response.booster_dose || 0,
          color: '#faad14'
        }
      ];
      
      setData(chartData);
    } catch (error) {
      console.error('Error fetching vaccination data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />;
  }

  return (
    <div className="chart-container">
      <ResponsiveContainer width="100%" height={400}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="count" fill="#1890ff" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default VaccinationChart;