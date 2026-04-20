import { Component, ElementRef, ViewChild, inject, ChangeDetectorRef, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { marked } from 'marked';
import { LlmService } from '../../../core/services/llm.service';

interface ChatMessage {
  role: 'user' | 'agent';
  text: string;
  html?: string;
}

@Component({
  selector: 'app-chatbot',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './chatbot.component.html',
  styles: [`
    ::ng-deep .markdown-body h1,
    ::ng-deep .markdown-body h2,
    ::ng-deep .markdown-body h3 {
      font-weight: 700;
      margin-top: 0.75rem;
      margin-bottom: 0.5rem;
    }
    ::ng-deep .markdown-body h1 { font-size: 1.25rem; }
    ::ng-deep .markdown-body h2 { font-size: 1.15rem; }
    ::ng-deep .markdown-body h3 { font-size: 1.05rem; }
    ::ng-deep .markdown-body p { margin-bottom: 0.5rem; }
    ::ng-deep .markdown-body ul { list-style-type: disc; margin-left: 1.5rem; margin-bottom: 0.5rem; }
    ::ng-deep .markdown-body ol { list-style-type: decimal; margin-left: 1.5rem; margin-bottom: 0.5rem; }
    ::ng-deep .markdown-body li { margin-bottom: 0.25rem; }
    ::ng-deep .markdown-body code { background-color: rgba(0,0,0,0.2); padding: 0.1rem 0.3rem; border-radius: 0.2rem; font-family: monospace; }
    ::ng-deep .markdown-body pre { background-color: rgba(0,0,0,0.3); padding: 0.5rem; border-radius: 0.375rem; overflow-x: auto; margin-bottom: 0.5rem; }
    ::ng-deep .markdown-body pre code { background-color: transparent; padding: 0; }
  `]
})
export class ChatbotComponent {
  @ViewChild('scrollContainer') private scrollContainer!: ElementRef;
  
  private llmService = inject(LlmService);
  private cdr = inject(ChangeDetectorRef);

  isOpen = false;
  isLoading = false;
  isResizing = false;
  panelWidth = 400;
  userInput = '';
  messages: ChatMessage[] = [
    { role: 'agent', text: 'Hello! I am your AI assistant. How can I help you mitigate attack paths today?' }
  ];


  toggleChat() {
    this.isOpen = !this.isOpen;
  }

  startResize(event: MouseEvent) {
    this.isResizing = true;
    event.preventDefault();
  }

  @HostListener('document:mousemove', ['$event'])
  onMouseMove(event: MouseEvent) {
    if (!this.isResizing) return;
    const newWidth = window.innerWidth - event.clientX;
    // Set min and max limits for the panel width
    if (newWidth >= 300 && newWidth <= window.innerWidth * 0.8) {
      this.panelWidth = newWidth;
    }
  }

  @HostListener('document:mouseup', ['$event'])
  onMouseUp(event: MouseEvent) {
    if (this.isResizing) {
      this.isResizing = false;
    }
  }

  sendMessage() {
    if (!this.userInput.trim() || this.isLoading) return;

    const question = this.userInput.trim();
    this.messages.push({ role: 'user', text: question, html: question });
    this.userInput = '';
    this.isLoading = true;
    setTimeout(() => this.scrollToBottom(), 50);

    this.llmService.askQuestion(question).subscribe({
      next: async (res) => {
        const rawText = res.response;
        const htmlContent = await marked.parse(rawText);
        this.messages.push({ role: 'agent', text: rawText, html: htmlContent });
        this.isLoading = false;
        this.cdr.detectChanges();
        setTimeout(() => this.scrollToBottom(), 50);
      },
      error: (err) => {
        console.error('LLM Error:', err);
        this.messages.push({ role: 'agent', text: 'Sorry, I encountered an error communicating with the server.' });
        this.isLoading = false;
        this.cdr.detectChanges();
        setTimeout(() => this.scrollToBottom(), 50);
      }
    });
  }

  private scrollToBottom(): void {
    try {
      if (this.scrollContainer) {
        this.scrollContainer.nativeElement.scrollTop = this.scrollContainer.nativeElement.scrollHeight;
      }
    } catch(err) { }
  }
}
