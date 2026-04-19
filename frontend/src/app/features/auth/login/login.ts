import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../../core/services/auth';
import { CyberBackgroundComponent } from '../../../shared/components/cyber-background/cyber-background';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, CyberBackgroundComponent],
  templateUrl: './login.html',
  styleUrl: './login.css'
})
export class LoginComponent {

  email = '';
  password = '';

  constructor(private authService: AuthService, private router: Router) { }

  login() {
    console.log(this.email, this.password)

    this.authService.login({
      email: this.email,
      password: this.password
    }).subscribe({
      next: (response) => {
        console.log('Login successful!', response);
        this.router.navigate(['/dashboard']);
      },
      error: (err) => {
        console.error('Login failed', err);
      }
    });
  }

}
