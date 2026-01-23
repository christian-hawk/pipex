import { inject } from '@angular/core';
import { Store } from '../store/store.service';
import { Toaster } from '../toaster/toaster.service';
import { ActivatedRouteSnapshot, CanActivateFn, Router, RouterStateSnapshot } from '@angular/router';

export const IsLogged: CanActivateFn = async (
	route: ActivatedRouteSnapshot,
	state: RouterStateSnapshot,	
): Promise<boolean> => {
	const store = inject(Store);
	const toaster = inject(Toaster);
	const router = inject(Router);
	let logged = await store.isLogged();
	if (!logged) {
		toaster.error("ERROR: User not logged");
		router.navigate(["login"]);
		return false;
	}
	return true;
}
