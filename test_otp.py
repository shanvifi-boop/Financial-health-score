from supabase import create_client
import os

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_ANON_KEY")
)

supabase.auth.sign_in_with_otp({
    "email": "shanvifi@gmail.com"
})

print("OTP sent. Check your email!")
