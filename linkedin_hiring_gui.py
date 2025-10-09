#!/usr/bin/env python3
"""
LinkedIn Hiring Automation - GUI Version
========================================
Beautiful GUI interface for managing the complete hiring workflow
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import json
from pathlib import Path
from datetime import datetime
import sys

# Import the automation system
from linkedin_hiring_automation import HiringWorkflow, JobPostManager, CommentMonitor, OutreachManager, DATA_DIR


class HiringAutomationGUI:
    """GUI for LinkedIn Hiring Automation"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("LinkedIn Hiring Automation")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        self.workflow = HiringWorkflow()
        self.current_post_url = None
        
        # Configure style
        self.setup_styles()
        
        # Create UI
        self.create_header()
        self.create_tabs()
        self.create_status_bar()
        
        # Load existing data
        self.load_existing_data()
    
    def setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Header.TLabel', font=('Arial', 20, 'bold'), background='#f0f0f0')
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'), background='#f0f0f0')
        style.configure('TButton', padding=10, font=('Arial', 10))
        style.configure('Success.TButton', background='#4CAF50', foreground='white')
        style.configure('Primary.TButton', background='#2196F3', foreground='white')
    
    def create_header(self):
        """Create header with title"""
        header_frame = tk.Frame(self.root, bg='#2196F3', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title = tk.Label(
            header_frame,
            text="🎯 LinkedIn Hiring Automation",
            font=('Arial', 24, 'bold'),
            bg='#2196F3',
            fg='white'
        )
        title.pack(pady=20)
    
    def create_tabs(self):
        """Create tabbed interface"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Job Posting
        self.tab_posting = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_posting, text='📝 1. Post Job')
        self.create_posting_tab()
        
        # Tab 2: Monitor Comments
        self.tab_monitor = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_monitor, text='👀 2. Monitor Comments')
        self.create_monitor_tab()
        
        # Tab 3: Candidates
        self.tab_candidates = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_candidates, text='👥 3. Candidates')
        self.create_candidates_tab()
        
        # Tab 4: Email Outreach
        self.tab_outreach = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_outreach, text='📧 4. Send Emails')
        self.create_outreach_tab()
    
    def create_posting_tab(self):
        """Create job posting tab"""
        frame = ttk.Frame(self.tab_posting, padding=20)
        frame.pack(fill='both', expand=True)
        
        # Title
        title = ttk.Label(frame, text="Post Job Opening", style='Title.TLabel')
        title.pack(anchor='w', pady=(0, 20))
        
        # Job Title
        ttk.Label(frame, text="Job Title:").pack(anchor='w')
        self.entry_job_title = ttk.Entry(frame, width=50, font=('Arial', 10))
        self.entry_job_title.pack(fill='x', pady=(0, 10))
        self.entry_job_title.insert(0, "AI Engineer")
        
        # Company
        ttk.Label(frame, text="Company Name:").pack(anchor='w')
        self.entry_company = ttk.Entry(frame, width=50, font=('Arial', 10))
        self.entry_company.pack(fill='x', pady=(0, 10))
        self.entry_company.insert(0, "Qlu.ai")
        
        # Job Description
        ttk.Label(frame, text="Job Description:").pack(anchor='w')
        self.text_job_desc = scrolledtext.ScrolledText(frame, width=60, height=5, font=('Arial', 10))
        self.text_job_desc.pack(fill='both', expand=True, pady=(0, 10))
        self.text_job_desc.insert('1.0', "We're looking for a talented AI Engineer to join our team...")
        
        # Contact Email
        ttk.Label(frame, text="Contact Email:").pack(anchor='w')
        self.entry_contact_email = ttk.Entry(frame, width=50, font=('Arial', 10))
        self.entry_contact_email.pack(fill='x', pady=(0, 20))
        self.entry_contact_email.insert(0, "careers@company.com")
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill='x')
        
        self.btn_generate = ttk.Button(
            button_frame,
            text="🤖 Generate Post",
            command=self.generate_post,
            style='Primary.TButton'
        )
        self.btn_generate.pack(side='left', padx=(0, 10))
        
        self.btn_post = ttk.Button(
            button_frame,
            text="📱 Post to LinkedIn",
            command=self.post_to_linkedin,
            state='disabled',
            style='Success.TButton'
        )
        self.btn_post.pack(side='left')
        
        # Generated Post Preview
        ttk.Label(frame, text="Generated Post Preview:").pack(anchor='w', pady=(20, 5))
        self.text_post_preview = scrolledtext.ScrolledText(frame, width=60, height=10, font=('Arial', 10))
        self.text_post_preview.pack(fill='both', expand=True)
        self.text_post_preview.config(state='disabled')
    
    def create_monitor_tab(self):
        """Create comment monitoring tab"""
        frame = ttk.Frame(self.tab_monitor, padding=20)
        frame.pack(fill='both', expand=True)
        
        # Title
        title = ttk.Label(frame, text="Monitor Post Comments", style='Title.TLabel')
        title.pack(anchor='w', pady=(0, 20))
        
        # Post URL
        url_frame = ttk.Frame(frame)
        url_frame.pack(fill='x', pady=(0, 20))
        
        ttk.Label(url_frame, text="Post URL:").pack(side='left', padx=(0, 10))
        self.entry_post_url = ttk.Entry(url_frame, width=60, font=('Arial', 10))
        self.entry_post_url.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        self.btn_monitor = ttk.Button(
            url_frame,
            text="👀 Check Comments",
            command=self.monitor_comments,
            style='Primary.TButton'
        )
        self.btn_monitor.pack(side='left')
        
        # Comments Display
        ttk.Label(frame, text="Comments Found:").pack(anchor='w', pady=(0, 5))
        self.text_comments = scrolledtext.ScrolledText(frame, width=60, height=20, font=('Arial', 10))
        self.text_comments.pack(fill='both', expand=True)
        self.text_comments.config(state='disabled')
    
    def create_candidates_tab(self):
        """Create candidates management tab"""
        frame = ttk.Frame(self.tab_candidates, padding=20)
        frame.pack(fill='both', expand=True)
        
        # Title
        title = ttk.Label(frame, text="Candidate Management", style='Title.TLabel')
        title.pack(anchor='w', pady=(0, 20))
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill='x', pady=(0, 10))
        
        self.btn_refresh_candidates = ttk.Button(
            button_frame,
            text="🔄 Refresh Candidates",
            command=self.refresh_candidates,
            style='Primary.TButton'
        )
        self.btn_refresh_candidates.pack(side='left', padx=(0, 10))
        
        self.btn_analyze = ttk.Button(
            button_frame,
            text="📊 Analyze with AI",
            command=self.analyze_candidates,
            style='Primary.TButton'
        )
        self.btn_analyze.pack(side='left')
        
        # Candidates List
        self.tree_candidates = ttk.Treeview(
            frame,
            columns=('Name', 'Email', 'Intent', 'Status'),
            show='headings',
            height=15
        )
        
        self.tree_candidates.heading('Name', text='Name')
        self.tree_candidates.heading('Email', text='Email')
        self.tree_candidates.heading('Intent', text='Intent Score')
        self.tree_candidates.heading('Status', text='Status')
        
        self.tree_candidates.column('Name', width=200)
        self.tree_candidates.column('Email', width=250)
        self.tree_candidates.column('Intent', width=100)
        self.tree_candidates.column('Status', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.tree_candidates.yview)
        self.tree_candidates.configure(yscrollcommand=scrollbar.set)
        
        self.tree_candidates.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_outreach_tab(self):
        """Create email outreach tab"""
        frame = ttk.Frame(self.tab_outreach, padding=20)
        frame.pack(fill='both', expand=True)
        
        # Title
        title = ttk.Label(frame, text="Email Outreach", style='Title.TLabel')
        title.pack(anchor='w', pady=(0, 20))
        
        # Stats
        self.stats_frame = ttk.LabelFrame(frame, text="Statistics", padding=10)
        self.stats_frame.pack(fill='x', pady=(0, 20))
        
        self.label_total_candidates = ttk.Label(self.stats_frame, text="Total Candidates: 0")
        self.label_total_candidates.pack(anchor='w')
        
        self.label_with_email = ttk.Label(self.stats_frame, text="With Email: 0")
        self.label_with_email.pack(anchor='w')
        
        self.label_contacted = ttk.Label(self.stats_frame, text="Contacted: 0")
        self.label_contacted.pack(anchor='w')
        
        # Send Emails Button
        self.btn_send_emails = ttk.Button(
            frame,
            text="📧 Send Outreach Emails",
            command=self.send_outreach_emails,
            style='Success.TButton'
        )
        self.btn_send_emails.pack(pady=20)
        
        # Email Log
        ttk.Label(frame, text="Email Log:").pack(anchor='w', pady=(0, 5))
        self.text_email_log = scrolledtext.ScrolledText(frame, width=60, height=15, font=('Arial', 10))
        self.text_email_log.pack(fill='both', expand=True)
        self.text_email_log.config(state='disabled')
    
    def create_status_bar(self):
        """Create status bar at bottom"""
        self.status_bar = tk.Label(
            self.root,
            text="Ready",
            bd=1,
            relief='sunken',
            anchor='w',
            bg='#e0e0e0',
            font=('Arial', 9)
        )
        self.status_bar.pack(side='bottom', fill='x')
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()
    
    def log_to_text(self, text_widget, message):
        """Log message to text widget"""
        text_widget.config(state='normal')
        text_widget.insert('end', f"{message}\n")
        text_widget.see('end')
        text_widget.config(state='disabled')
        self.root.update_idletasks()
    
    def load_existing_data(self):
        """Load existing job post and candidates"""
        # Load job post
        post_file = DATA_DIR / "current_job_post.json"
        if post_file.exists():
            with open(post_file) as f:
                post_data = json.load(f)
            self.entry_post_url.insert(0, post_data.get('url', ''))
            self.current_post_url = post_data.get('url')
        
        # Load candidates
        self.refresh_candidates()
    
    def generate_post(self):
        """Generate job post using AI"""
        self.update_status("Generating job post...")
        
        job_title = self.entry_job_title.get()
        company = self.entry_company.get()
        job_description = self.text_job_desc.get('1.0', 'end').strip()
        contact_email = self.entry_contact_email.get()
        
        if not all([job_title, company, job_description, contact_email]):
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        call_to_action = f"Interested? Email us at {contact_email} or comment below!"
        
        def generate_thread():
            try:
                content = self.workflow.job_post_manager.generate_job_post(
                    job_title, company, job_description, call_to_action
                )
                
                if content:
                    self.text_post_preview.config(state='normal')
                    self.text_post_preview.delete('1.0', 'end')
                    self.text_post_preview.insert('1.0', content)
                    self.text_post_preview.config(state='disabled')
                    
                    self.btn_post.config(state='normal')
                    self.generated_content = content
                    self.update_status("Post generated successfully!")
                    messagebox.showinfo("Success", "Job post generated! Review and click 'Post to LinkedIn'")
                else:
                    self.update_status("Failed to generate post")
                    messagebox.showerror("Error", "Failed to generate job post")
            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                messagebox.showerror("Error", f"Failed to generate post: {str(e)}")
        
        thread = threading.Thread(target=generate_thread, daemon=True)
        thread.start()
    
    def post_to_linkedin(self):
        """Post job to LinkedIn"""
        if not hasattr(self, 'generated_content'):
            messagebox.showerror("Error", "Please generate post first")
            return
        
        self.update_status("Posting to LinkedIn...")
        messagebox.showinfo(
            "Post to LinkedIn",
            "The browser will open to post the job.\n\n"
            "After posting:\n"
            "1. Copy the post URL\n"
            "2. Return here and enter the URL\n\n"
            "Click OK to continue..."
        )
        
        def post_thread():
            try:
                post_url = self.workflow.job_post_manager.post_to_linkedin(self.generated_content)
                
                if post_url:
                    self.current_post_url = post_url
                    self.entry_post_url.delete(0, 'end')
                    self.entry_post_url.insert(0, post_url)
                    self.update_status("Posted successfully!")
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"Job posted!\nURL: {post_url}"))
                else:
                    self.update_status("Posting failed")
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to post job"))
            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to post: {str(e)}"))
        
        thread = threading.Thread(target=post_thread, daemon=True)
        thread.start()
    
    def monitor_comments(self):
        """Monitor comments on the post"""
        post_url = self.entry_post_url.get()
        
        if not post_url:
            messagebox.showerror("Error", "Please enter post URL")
            return
        
        self.update_status("Monitoring comments...")
        self.log_to_text(self.text_comments, "Starting comment monitoring...")
        
        def monitor_thread():
            try:
                comments = self.workflow.comment_monitor.extract_comments_from_post(post_url)
                
                if comments:
                    self.log_to_text(self.text_comments, f"\n✅ Found {len(comments)} comments:\n")
                    
                    for idx, comment in enumerate(comments, 1):
                        self.log_to_text(
                            self.text_comments,
                            f"{idx}. {comment['author']}\n   {comment['text'][:100]}...\n"
                        )
                    
                    # Extract candidate info
                    candidates = self.workflow.comment_monitor.extract_contact_info(comments)
                    
                    self.update_status(f"Found {len(candidates)} candidates")
                    self.refresh_candidates()
                    self.root.after(0, lambda: messagebox.showinfo(
                        "Success",
                        f"Found {len(comments)} comments\n{len(candidates)} candidates identified"
                    ))
                else:
                    self.log_to_text(self.text_comments, "No comments found")
                    self.update_status("No comments found")
                    self.root.after(0, lambda: messagebox.showinfo("Info", "No comments found on this post"))
            except Exception as e:
                self.log_to_text(self.text_comments, f"Error: {str(e)}")
                self.update_status(f"Error: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to monitor comments: {str(e)}"))
        
        thread = threading.Thread(target=monitor_thread, daemon=True)
        thread.start()
    
    def refresh_candidates(self):
        """Refresh candidates list"""
        candidates_file = DATA_DIR / "candidates.json"
        
        # Clear existing
        for item in self.tree_candidates.get_children():
            self.tree_candidates.delete(item)
        
        if not candidates_file.exists():
            self.update_stats(0, 0, 0)
            return
        
        try:
            with open(candidates_file) as f:
                candidates = json.load(f)
            
            total = len(candidates)
            with_email = 0
            contacted = 0
            
            for candidate in candidates:
                name = candidate.get('name', 'Unknown')
                emails = candidate.get('emails', [])
                email = emails[0] if emails else 'No email'
                intent = candidate.get('intent_score', 0)
                status = '✅ Contacted' if candidate.get('contacted', False) else '⏳ Pending'
                
                if emails:
                    with_email += 1
                if candidate.get('contacted', False):
                    contacted += 1
                
                self.tree_candidates.insert('', 'end', values=(name, email, f"{intent}/10", status))
            
            self.update_stats(total, with_email, contacted)
            self.update_status(f"Loaded {total} candidates")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load candidates: {str(e)}")
    
    def analyze_candidates(self):
        """Re-analyze candidates with AI"""
        self.update_status("Analyzing candidates...")
        
        messagebox.showinfo(
            "Analyze Candidates",
            "This will re-analyze all candidates using AI to score their intent.\n\n"
            "This may take a few moments..."
        )
        
        def analyze_thread():
            try:
                candidates_file = DATA_DIR / "candidates.json"
                if not candidates_file.exists():
                    self.root.after(0, lambda: messagebox.showinfo("Info", "No candidates to analyze"))
                    return
                
                with open(candidates_file) as f:
                    candidates = json.load(f)
                
                for candidate in candidates:
                    intent_score = self.workflow.comment_monitor._analyze_candidate_intent(
                        candidate['comment']
                    )
                    candidate['intent_score'] = intent_score
                
                with open(candidates_file, 'w') as f:
                    json.dump(candidates, f, indent=2)
                
                self.refresh_candidates()
                self.update_status("Analysis complete")
                self.root.after(0, lambda: messagebox.showinfo("Success", "Candidates analyzed successfully!"))
                
            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"Analysis failed: {str(e)}"))
        
        thread = threading.Thread(target=analyze_thread, daemon=True)
        thread.start()
    
    def update_stats(self, total, with_email, contacted):
        """Update statistics labels"""
        self.label_total_candidates.config(text=f"Total Candidates: {total}")
        self.label_with_email.config(text=f"With Email: {with_email}")
        self.label_contacted.config(text=f"Contacted: {contacted}")
    
    def send_outreach_emails(self):
        """Send outreach emails to candidates"""
        job_title = self.entry_job_title.get()
        company = self.entry_company.get()
        
        if not job_title or not company:
            messagebox.showerror("Error", "Please enter job title and company name")
            return
        
        candidates_file = DATA_DIR / "candidates.json"
        if not candidates_file.exists():
            messagebox.showinfo("Info", "No candidates found")
            return
        
        with open(candidates_file) as f:
            candidates = json.load(f)
        
        candidates_with_email = [c for c in candidates if c.get('emails') and not c.get('contacted')]
        
        if not candidates_with_email:
            messagebox.showinfo("Info", "No candidates with email addresses to contact")
            return
        
        confirm = messagebox.askyesno(
            "Confirm Email Sending",
            f"Send outreach emails to {len(candidates_with_email)} candidates?\n\n"
            "The browser will open to send emails via Gmail."
        )
        
        if not confirm:
            return
        
        self.update_status("Sending emails...")
        self.log_to_text(self.text_email_log, "Starting email outreach...")
        
        def send_thread():
            try:
                self.workflow.outreach_manager.send_emails_to_candidates(
                    candidates, job_title, company
                )
                
                self.refresh_candidates()
                self.update_status("Emails sent successfully!")
                self.root.after(0, lambda: messagebox.showinfo("Success", "Outreach emails sent!"))
                
            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to send emails: {str(e)}"))
        
        thread = threading.Thread(target=send_thread, daemon=True)
        thread.start()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = HiringAutomationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()



