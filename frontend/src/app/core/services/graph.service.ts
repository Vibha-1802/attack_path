import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class GraphService {
  private http = inject(HttpClient);
  private apiUrl = 'http://localhost:3000/graph';

  getFullGraph(): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/full-graph`, {
      withCredentials: true
    });
  }
}
