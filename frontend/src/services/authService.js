
import { requireSupabase } from "../lib/supabase";

// 1. Register a new user
export async function registerUser(fullName, email, password) {
  const client = requireSupabase();

  const { data, error } = await client.auth.signUp({
    email: email.trim(),
    password,
    options: {
      data: {
        full_name: fullName.trim(),
      },
    },
  });

  if (error) throw error;

  return data;
}

// 2. Verify numerical email OTP
export async function verifyEmailOtp(email, otp) {
  const client = requireSupabase();

  const { data, error } = await client.auth.verifyOtp({
    email: email.trim(),
    token: otp.trim(),
    type: "email",
  });

  if (error) throw error;

  if (!data.session) {
    throw new Error(
      "OTP verified, but no active session was returned."
    );
  }

  return data;
}

// 3. Resend signup OTP
export async function resendEmailOtp(email) {
  const client = requireSupabase();

  const { data, error } = await client.auth.resend({
    type: "signup",
    email: email.trim(),
  });

  if (error) throw error;

  return data;
}

// 4. Login
export async function loginUser(email, password) {
  const client = requireSupabase();

  const { data, error } = await client.auth.signInWithPassword({
    email: email.trim(),
    password,
  });

  if (error) throw error;

  if (!data.session) {
    throw new Error("Login did not return an active session.");
  }

  return data;
}

// 5. Request password reset email
export async function requestPasswordReset(email) {
  const client = requireSupabase();

  const { data, error } = await client.auth.resetPasswordForEmail(
    email.trim(),
    {
      redirectTo: `${window.location.origin}/reset-password`,
    }
  );

  if (error) throw error;

  return data;
}

// 6. Update password
export async function updatePassword(newPassword) {
  const client = requireSupabase();

  const { data, error } = await client.auth.updateUser({
    password: newPassword,
  });

  if (error) throw error;

  return data;
}

// 7. Get current session
export async function getCurrentSession() {
  const client = requireSupabase();

  const { data, error } = await client.auth.getSession();

  if (error) throw error;

  return data.session;
}

// 8. Logout
export async function logoutUser() {
  const client = requireSupabase();

  const { error } = await client.auth.signOut();

  if (error) throw error;
}

// 9. Listen for authentication changes
export function subscribeToAuthChanges(callback) {
  const client = requireSupabase();

  const {
    data: { subscription },
  } = client.auth.onAuthStateChange(callback);

  return () => subscription.unsubscribe();
}

// 10. Fetch authenticated user's profile
export async function getUserProfile(userId) {
  const client = requireSupabase();

  const { data, error } = await client
    .from("profiles")
    .select("id, full_name, phone, preferred_language")
    .eq("id", userId)
    .single();

  if (error) throw error;

  return data;
}
