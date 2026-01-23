import { Routes } from "@angular/router";
import { ClientPage } from "./client-page/client-page";
import { ClientView } from "./client-view/client-view";

export const routes: Routes = [
	{ path: '', component: ClientPage },
	{ path: 'view/:id', component: ClientView },
];
