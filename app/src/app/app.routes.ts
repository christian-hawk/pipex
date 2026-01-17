import { Routes } from '@angular/router';
import { LoginComponent } from './pages/login/login.component';
import { MainAppComponent } from './shared/layout/main-app/main-app.component';
import { IsLogged } from './services/auth/auth-guard.service';
import { Home } from './features/home/home/home';

export const routes: Routes = [
	{ path: '', redirectTo: 'app', pathMatch: 'full' },
	{ path: 'login', component: LoginComponent, },
	{
		path: 'app',
		component: MainAppComponent,
		// canActivate: [IsLogged],
		children: [
			{ path: "home", component: Home, },
			{ path: "compass", loadChildren: () => import("./features/compass/compass-module").then(m => m.CompassModule), },
		],
	},
];
