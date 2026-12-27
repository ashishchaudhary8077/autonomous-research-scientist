import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import ResearchDashboard from './pages/ResearchDashboard';
import Layout from './components/Layout';

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<ResearchDashboard />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
};

export default App;
