"""
Microsoft Edge Bot - Word Search Automation
This bot opens Microsoft Edge browser and performs word searches.
"""

import time
import random
import os
import argparse
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class EdgeSearchBot:
    """Microsoft Edge automation bot for performing random word searches."""
    
    def __init__(self, headless=False, profile_name='Default', mobile=False):
        """
        Initialize the Edge bot.
        
        Args:
            headless (bool): Run browser in headless mode if True
            profile_name (str): Edge profile to use ('Default', 'Profile 1', etc.)
            mobile (bool): Run in mobile mode if True
        """
        self.driver = None
        self.headless = headless
        self.profile_name = profile_name
        self.mobile = mobile
        self.search_count = 0
        
    def setup_driver(self):
        """Set up and configure the Edge WebDriver."""
        try:
            edge_options = Options()
            
            # Set the binary location to use the installed Edge browser
            edge_options.binary_location = '/usr/bin/microsoft-edge'
            
            # Use your existing Microsoft profile
            # Note: Using the same profile as your regular browser
            user_data_dir = os.path.expanduser('~/.config/microsoft-edge')
            edge_options.add_argument(f'--user-data-dir={user_data_dir}')
            
            # Use the specified profile
            edge_options.add_argument(f'--profile-directory={self.profile_name}')
            print(f"→ Using profile: {self.profile_name}")
            
            # Mobile mode - simulate mobile browser
            if self.mobile:
                mobile_user_agent = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 EdgA/131.0.0.0'
                edge_options.add_argument(f'--user-agent={mobile_user_agent}')
                edge_options.add_argument('--window-size=412,915')  # Mobile screen size
                print("→ Running in mobile mode")
            
            # Important: Disable automation detection to maintain login
            edge_options.add_argument('--disable-web-security')
            edge_options.add_argument('--disable-features=IsolateOrigins,site-per-process')
            edge_options.add_argument('--disable-site-isolation-trials')
            
            if self.headless:
                edge_options.add_argument('--headless')
                edge_options.add_argument('--disable-gpu')
            
            # Additional options for better stability
            edge_options.add_argument('--disable-blink-features=AutomationControlled')
            edge_options.add_argument('--disable-dev-shm-usage')
            edge_options.add_argument('--no-sandbox')
            edge_options.add_argument('--remote-debugging-port=9222')
            edge_options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
            edge_options.add_experimental_option('useAutomationExtension', False)
            
            print("→ Setting up Edge driver...")
            print("→ Loading Microsoft profile...")
            
            # Use the Edge driver at the specified location
            service = Service('/usr/local/bin/msedgedriver/msedgedriver')
            self.driver = webdriver.Edge(service=service, options=edge_options)
            
            print("✓ Microsoft Edge browser initialized successfully!")
            return True
            
        except Exception as e:
            print(f"✗ Error setting up Edge driver: {e}")
            return False
    
    def perform_search(self, search_query):
        """
        Perform a search on Bing using Microsoft Edge.
        
        Args:
            search_query (str): The search term to look up
        """
        try:
            # Navigate to Bing
            self.driver.get('https://www.bing.com')
            print(f"→ Navigated to Bing.com")
            
            # Wait for search box to be present
            wait = WebDriverWait(self.driver, 10)
            search_box = wait.until(
                EC.presence_of_element_located((By.NAME, 'q'))
            )
            
            # Clear search box
            search_box.clear()
            
            # Type character by character with random delays (human-like typing)
            for char in search_query:
                search_box.send_keys(char)
                # Random delay between 0.05 and 0.15 seconds per character
                time.sleep(random.uniform(0.05, 0.15))
            
            print(f"→ Searching for: '{search_query}'")
            
            # Small pause before pressing Enter (simulate reading what was typed)
            time.sleep(random.uniform(0.3, 0.7))
            
            # Submit the search
            search_box.send_keys(Keys.RETURN)
            
            # Wait for results to load
            wait.until(EC.presence_of_element_located((By.ID, 'b_results')))
            
            self.search_count += 1
            print(f"✓ Search #{self.search_count} completed successfully!")
            
        except Exception as e:
            print(f"✗ Error performing search: {e}")
    
    def run(self, word_list, delay_between_searches=3):
        """
        Run the bot to perform searches for all words in the list.
        
        Args:
            word_list (list): Word list to search (required)
            delay_between_searches (int): Delay in seconds between searches
        """
        if not self.setup_driver():
            print("✗ Failed to initialize browser. Exiting...")
            return
        
        if not word_list:
            print("✗ Error: No words to search. Please add words to words.txt file.")
            return
        
        try:
            print(f"\n{'='*60}")
            print(f"Starting Microsoft Edge Search Bot")
            print(f"Total words to search: {len(word_list)}")
            print(f"{'='*60}\n")
            
            # Loop through all words in order
            for i, search_word in enumerate(word_list):
                print(f"\n--- Search {i+1}/{len(word_list)} ---")
                self.perform_search(search_word)
                
                if i < len(word_list) - 1:  # Don't delay after the last search
                    time.sleep(delay_between_searches)
            
            print(f"\n{'='*60}")
            print(f"✓ Bot completed successfully!")
            print(f"Total searches performed: {self.search_count}")
            print(f"{'='*60}\n")
            
        except KeyboardInterrupt:
            print("\n\n⚠ Bot interrupted by user")
        except Exception as e:
            print(f"\n✗ Unexpected error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources and close the browser."""
        if self.driver:
            print("\n→ Closing browser...")
            self.driver.quit()
            print("✓ Browser closed successfully!")


def load_word_list_from_file(filename='words.txt'):
    """
    Load word list from a text file.
    
    Args:
        filename (str): Path to the word list file
        
    Returns:
        list: List of words, or None if file doesn't exist
    """
    try:
        with open(filename, 'r') as f:
            words = [line.strip() for line in f if line.strip()]
        return words
    except FileNotFoundError:
        return None


def main():
    """Main function to run the Edge Search Bot."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Microsoft Edge Search Bot - Automated Bing searches')
    parser.add_argument('--profile', '-p', type=str, default='Default',
                        help='Edge profile name (e.g., "Default", "Profile 1", "Profile 2")')
    parser.add_argument('--headless', action='store_true',
                        help='Run browser in headless mode (no GUI)')
    parser.add_argument('--delay', '-d', type=int, default=3,
                        help='Delay between searches in seconds (default: 3)')
    parser.add_argument('--mobile', '-m', action='store_true',
                        help='Run in mobile mode (simulates mobile browser)')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("Microsoft Edge Search Bot")
    print("="*60)
    
    print(f"→ Using Edge profile: {args.profile}")
    if args.headless:
        print("→ Running in headless mode")
    if args.mobile:
        print("→ Running in mobile mode")
    print()
    
    # Load word list from file (required)
    word_list = load_word_list_from_file('words.txt')
    if not word_list:
        print("✗ Error: words.txt file not found or empty!")
        print("→ Please create a words.txt file with one search term per line.")
        return
    
    print(f"✓ Loaded {len(word_list)} words from words.txt\n")
    
    # Create and run the bot
    bot = EdgeSearchBot(headless=args.headless, profile_name=args.profile, mobile=args.mobile)
    bot.run(
        word_list=word_list,
        delay_between_searches=args.delay
    )


if __name__ == "__main__":
    
    main()
