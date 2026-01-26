import { Injectable } from '@angular/core';
import { CompassApi } from './compass.api';

@Injectable({
	providedIn: 'root',
})
export class CompassService {

	constructor (
		private api: CompassApi,
	) { }

	public getAdvisors(): string[] {
		return ["Ben","Jill","Jake","Joel","Joe","Victoria","Jessica","Cole","April",];
	}

}