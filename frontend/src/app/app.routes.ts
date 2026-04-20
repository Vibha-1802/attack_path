import { Routes } from '@angular/router';
import { LoginComponent } from './features/auth/login/login';
import { Register } from './features/auth/register/register';
import { DashboardComponent } from './features/network-graph/dashboard/dashboard';

import { authGuard } from './core/guards/auth-guard';

export const routes: Routes = [

{
  path: '',
  redirectTo: 'login',
  pathMatch: 'full'
},

{
  path: 'login',
  component: LoginComponent
},

{
  path: 'register',
  component: Register
},

{
  path: 'dashboard',
  component: DashboardComponent,
  canActivate: [authGuard]
}

];