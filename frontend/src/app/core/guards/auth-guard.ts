import { CanActivateFn, Router } from '@angular/router';
import { inject, PLATFORM_ID } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { AuthService } from '../services/auth';
import { map } from 'rxjs/operators';
import { of } from 'rxjs';

export const authGuard: CanActivateFn = (route, state) => {
  const platformId = inject(PLATFORM_ID);
  
  if (!isPlatformBrowser(platformId)) {
    // During Server-Side Rendering (SSR), the Node server doesn't have the browser's HttpOnly cookies.
    // Allow the route to load the shell, and the client-side API requests will handle actual auth validation.
    return true;
  }

  const authService = inject(AuthService);
  const router = inject(Router);

  return authService.verifySession().pipe(
    map(isValid => {
      if (isValid) {
        return true;
      }
      return router.parseUrl('/login');
    })
  );
};
