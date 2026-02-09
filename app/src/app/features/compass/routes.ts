import { Routes } from "@angular/router";
import { NewCompassHome } from "./new-compass-home/new-compass-home";

export const routes: Routes = [
	{ path: '', redirectTo: 'new', pathMatch: 'full' },
	{ path: 'new', component: NewCompassHome },
];
