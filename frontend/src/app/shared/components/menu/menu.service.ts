import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { MenuItem } from 'primeng/api';

@Injectable({
	providedIn: 'root'
})
export class MenuService {
	constructor(
	) { }

	public static menuBuilder = async (
		route: Router,
	): Promise<MenuItem[]> => {

		return [
			{
				label: "Dashboard",
				icon: "tachometer-alt",
				command: () => {},
			},
			{
				label: "Clients",
				icon: "users",
				command: () => route.navigate(["app", "households"]),
			},
			{
				label: "Meetings",
				icon: "calendar",
				command: () => {},
			},
			{
				label: "Alerts",
				icon: "exclamation-triangle",
				command: () => {},
			},
		];
	}

}
