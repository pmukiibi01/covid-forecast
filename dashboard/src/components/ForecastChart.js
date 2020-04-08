import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { Card } from 'antd';

const ForecastChart = ({ predictions = [], model, district }) => {
  if (!predictions.length) {
    return (
      <div style={{ 
        height: 400, 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        color: '#999'
      }}>
        No predictions available
      </div>
    );
  }

  return (
    <div className="chart-container">
      <ResponsiveContainer width="100%" height={400}>
        <AreaChart data={predictions}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="prediction_date" 
            tickFormatter={(value) => new Date(value).toLocaleDateString()}
          />
          <YAxis />
          <Tooltip 
            labelFormatter={(value) => new Date(value).toLocaleDateString()}
          />
          <Legend />
          <Area
            type="monotone"
            dataKey="confidence_upper"
            stackId="1"
            stroke="#87d068"
            fill="#87d068"
            fillOpacity={0.1}
            name="Upper Bound"
          />
          <Area
            type="monotone"
            dataKey="confidence_lower"
            stackId="1"
            stroke="#87d068"
            fill="#87d068"
            fillOpacity={0.1}
            name="Lower Bound"
          />
          <Line 
            type="monotone" 
            dataKey="predicted_cases" 
            stroke="#1890ff" 
            name="Predicted Cases"
            strokeWidth={3}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};

export default ForecastChart;