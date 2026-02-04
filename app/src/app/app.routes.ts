import { Routes } from '@angular/router';
import { LoginComponent } from './pages/login/login.component';
import { MainAppComponent } from './shared/layout/main-app/main-app.component';
import { IsLogged } from './services/auth/auth-guard.service';
import { Home } from './features/home/home/home';

export const routes: Routes = [
	{ path: '', redirectTo: 'login', pathMatch: 'full' },
	{ path: 'login', component: LoginComponent, },
	{
		path: 'app',
		component: MainAppComponent,
		// canActivate: [IsLogged],
		children: [
			{ path: "", redirectTo: "home", pathMatch: "full" },
			{ path: "home", component: Home, title: "Home" },
			{ path: "compass", loadChildren: () => import("./features/compass/compass-module").then(m => m.CompassModule), title: "Compass" },
			{ path: "households", loadChildren: () => import("./features/households/households-module").then(m => m.HouseholdsModule), title: "Households" },
			{ path: "clients", loadChildren: () => import("./features/clients/clients-module").then(m => m.ClientsModule), title: "Clients" },
		],
	},
];
