import os
import sys

# Ensure the src directory is in the python path so we can import the config module
# This assumes the example script is run from the project root or a subdirectory
# and that the config module is located at src/config.py
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    # Attempt to import the configuration module
    # In a real application, this would likely be: from src.config import get_config
    # Here we assume the module is named 'config' and is importable
    import config
except ImportError:
    # Fallback for demonstration purposes if running directly next to the file
    try:
        import src.config as config
    except ImportError:
        print("Error: Could not import the config module. Please ensure 'src/config.py' exists.")
        sys.exit(1)

def main():
    """
    Demonstrates how to use the configuration module in a rental verification application.
    
    This function simulates the startup of a service that relies on the configuration
    loaded by the config module. It handles potential configuration errors gracefully.
    """
    print("--- Rental Application Verification System Startup ---")

    try:
        # 1. Retrieve the configuration
        # The config module automatically validates environment variables on import.
        # If we reach this line, we know the environment is valid.
        app_config = config.get_config()

        print("\n[SUCCESS] Configuration loaded successfully.")
        
        # 2. Access configuration values using the typed dictionary keys
        print("\nCurrent Configuration:")
        print(f"  - SMTP Host:      {app_config['smtp_host']}")
        print(f"  - SMTP Port:      {app_config['smtp_port']} (Type: {type(app_config['smtp_port']).__name__})")
        print(f"  - SMTP User:      {app_config['smtp_user']}")
        print(f"  - From Email:     {app_config['from_email']}")
        
        # Masking API keys for security in logs
        toolhouse_key = app_config['toolhouse_api_key']
        masked_toolhouse = f\"{toolhouse_key[:4]}...{toolhouse_key[-4:]}\" if len(toolhouse_key) > 8 else "****"
        print(f"  - Toolhouse Key:  {masked_toolhouse}")

        rtrvr_key = app_config['rtrvr_api_key']
        masked_rtrvr = f\"{rtrvr_key[:4]}...{rtrvr_key[-4:]}\" if len(rtrvr_key) > 8 else "****"
        print(f"  - Rtrvr Key:      {masked_rtrvr}")

        # 3. Simulate using the config in a service
        print("\n[INFO] Initializing Email Service...")
        # simulate_email_service_init(app_config['smtp_host'], app_config['smtp_port'])
        print(f"Connected to SMTP server at {app_config['smtp_host']}:{app_config['smtp_port']}")

    except ValueError as e:
        # This block catches validation errors if validate_config() was called manually
        # or if the module import failed validation (though import errors usually crash earlier).
        print(f"\n[CRITICAL ERROR] Configuration invalid: {e}")
        print("Please check your .env file.")
        sys.exit(1)
    except KeyError as e:
        # This shouldn't happen if validate_config() works correctly, but good for safety.
        print(f"\n[ERROR] Missing expected configuration key: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == \"__main__\":
    # To test this script, ensure you have a .env file in the project root with:
    # SMTP_HOST=smtp.gmail.com
    # SMTP_PORT=587
    # SMTP_USER=user@example.com
    # SMTP_PASSWORD=secret
    # FROM_EMAIL=noreply@example.com
    # TOOLHOUSE_API_KEY=th_12345
    # RTRVR_API_KEY=rt_67890
    
    main()