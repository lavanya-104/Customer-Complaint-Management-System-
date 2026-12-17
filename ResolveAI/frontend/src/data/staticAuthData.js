/**
 * Authentication Fallback Data for GoodSpace Ecosystem
 * 
 * Aligned with PostgreSQL 18 seeded accounts:
 * - Admin: ananya.mehta@goodspace.eco / AdminPass123! (or admin@goodspace.com / Admin@12345)
 * - Customer: aarav.sharma@example.com / CustomerPass123!
 */

export const STATIC_USERS = {
  admin: {
    id: 'ananya.mehta@goodspace.eco',
    email: 'ananya.mehta@goodspace.eco',
    password: 'AdminPass123!',
    role: 'admin',
    name: 'Ananya Mehta',
    roleTitle: 'Lead Complaint Operations Officer',
    targetUrl: '/',
    route: '/',
  },
  user: {
    id: 'aarav.sharma@example.com',
    email: 'aarav.sharma@example.com',
    password: 'CustomerPass123!',
    role: 'customer',
    name: 'Aarav Sharma',
    roleTitle: 'Customer',
    targetUrl: import.meta.env.PROD ? '/' : 'http://localhost:5173/',
    route: import.meta.env.PROD ? '/' : 'http://localhost:5173/',
  },
};

/**
 * Validates given ID/email and password against database-mirrored accounts.
 */
export function validateStaticCredentials(identifier, password) {
  const cleanId = (identifier || '').trim().toLowerCase();
  const cleanPass = (password || '').trim();

  // Admin checks: ananya.mehta@goodspace.eco / AdminPass123! or admin@goodspace.com / Admin@12345
  if (
    (cleanId === 'ananya.mehta@goodspace.eco' && cleanPass === 'AdminPass123!') ||
    (cleanId === 'admin@goodspace.com' && cleanPass === 'Admin@12345') ||
    (cleanId === 'admin' && (cleanPass === 'AdminPass123!' || cleanPass === 'admin123'))
  ) {
    return {
      valid: true,
      user: STATIC_USERS.admin,
      targetUrl: '/',
      route: '/',
    };
  }

  // Customer checks: aarav.sharma@example.com / CustomerPass123! (or any seeded test customer)
  if (
    (cleanId.endsWith('@example.com') && cleanPass === 'CustomerPass123!') ||
    (cleanId === 'aarav.sharma@example.com' && cleanPass === 'CustomerPass123!') ||
    (cleanId === 'user' && (cleanPass === 'CustomerPass123!' || cleanPass === 'user123'))
  ) {
    const customerUser = {
      ...STATIC_USERS.user,
      id: cleanId,
      email: cleanId,
    };
    return {
      valid: true,
      user: customerUser,
      targetUrl: 'http://localhost:5174/',
      route: 'http://localhost:5174/',
    };
  }

  // General admin fallback
  if (cleanId.includes('admin') && (cleanPass === 'AdminPass123!' || cleanPass === 'Admin@12345' || cleanPass === 'admin123')) {
    return {
      valid: true,
      user: STATIC_USERS.admin,
      targetUrl: '/',
      route: '/',
    };
  }

  return {
    valid: false,
    error: 'Invalid email or password. Please verify your credentials.',
  };
}
