import { Injectable } from '@angular/core';
import { CompassApi } from './compass.api';
import { firstValueFrom, Observable } from 'rxjs';

@Injectable({
	providedIn: 'root',
})
export class CompassService {

	constructor (
		private api: CompassApi,
	) { }

	public createCompass(activityId: string): Promise<any> {
		return firstValueFrom(this.api.createCompass(activityId));
	}

	public updateFields(session: string, data: any): Promise<any> {
		console.log("updating " + session, data);

		return new Promise((resolve, reject) => {
			resolve(true);
			this.api.compassUpdate(session, data)
				.subscribe({
					next: (res) => { resolve(res); },
					error: (err) => { reject(err); },
				});
		});
	}

	public getFromSession(session: string): Observable<any> {
		return this.api.getCompass(session);
	}

	public async getAdvisors(): Promise<string[]> {
		return await ["Ben","Jill","Jake","Joel","Joe","Victoria","Jessica","Cole","April",];
		// return firstValueFrom(this.api.getAdvisors());
	}

}