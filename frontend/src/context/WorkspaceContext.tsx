import React, { createContext, useContext, useState, useEffect } from 'react';
import { Tenant } from '../types';
import { ApiService } from '../services/api';

type UserRole = 'admin' | 'engineering' | 'finance' | 'hr';

interface WorkspaceContextType {
  currentTenant: Tenant;
  setCurrentTenant: (t: Tenant) => void;
  availableTenants: Tenant[];
  currentRole: UserRole;
  setCurrentRole: (r: UserRole) => void;
  authToken: string;
  refreshWorkspace: () => Promise<void>;
}

const defaultTenant: Tenant = {
  id: 'tenant-acme-uuid-001',
  name: 'Acme Corporation',
  slug: 'acme',
  created_at: new Date().toISOString()
};

const WorkspaceContext = createContext<WorkspaceContextType | undefined>(undefined);

export const WorkspaceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentTenant, setCurrentTenant] = useState<Tenant>(defaultTenant);
  const [availableTenants, setAvailableTenants] = useState<Tenant[]>([
    defaultTenant,
    { id: 'tenant-globex-uuid-002', name: 'Globex Industries', slug: 'globex', created_at: new Date().toISOString() }
  ]);
  const [currentRole, setCurrentRole] = useState<UserRole>('engineering');
  const [authToken, setAuthToken] = useState<string>('');

  const syncAuth = async (tenant: Tenant, role: UserRole) => {
    ApiService.setContext(tenant.id, role);
    const email = `${role}@${tenant.slug}.com`;
    const token = await ApiService.login(email, role, tenant.id);
    if (token) {
      setAuthToken(token);
      ApiService.setToken(token);
    }
  };

  const refreshWorkspace = async () => {
    const tenants = await ApiService.getTenants();
    if (tenants.length > 0) {
      setAvailableTenants(tenants);
    }
  };

  useEffect(() => {
    refreshWorkspace();
  }, []);

  useEffect(() => {
    syncAuth(currentTenant, currentRole);
  }, [currentTenant, currentRole]);

  return (
    <WorkspaceContext.Provider
      value={{
        currentTenant,
        setCurrentTenant,
        availableTenants,
        currentRole,
        setCurrentRole,
        authToken,
        refreshWorkspace
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
};

export const useWorkspace = () => {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error('useWorkspace must be used within a WorkspaceProvider');
  }
  return context;
};
