import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class LlmService {
  private http = inject(HttpClient);
  private apiUrl = 'http://localhost:8001/mitigate';

  askQuestion(question: string): Observable<{response: string}> {
    return this.http.post<{response: string}>(this.apiUrl, {
      question: question
    });
  }
}
