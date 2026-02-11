import { Injectable } from '@angular/core';
import { CompassApi } from './compass.api';
import { firstValueFrom, map, Observable } from 'rxjs';
import { iCompassAdvisor } from './compass.interface';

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

	/**
	 * Converts a field path and value to an object with the path as the key.
	 * Example: { field: "meeting.household.clients[0].lastName", value: "Smither" }
	 *   => { "meeting.household.clients[0].lastName": "Smither" }
	 */
	public fieldValueToObject(input: { field: string; value: any }): Record<string, any> {
		// Handle case where field is undefined or not provided
		if (!input || !input.field) {
			console.warn('fieldValueToObject called with invalid input:', input);
			return {};
		}

		const path = input.field
			.replace(/\[(\d+)\]/g, '.$1') // convert [0] to .0
			.split('.');

		let result: any = {};
		let current = result;

		for (let i = 0; i < path.length; i++) {
			const key = path[i];
			const isLast = i === path.length - 1;
			const nextKey = path[i + 1];

			// If nextKey is a number, treat as array
			if (!isLast && /^\d+$/.test(nextKey)) {
				current[key] = current[key] || [];
				current = current[key];
			} else if (/^\d+$/.test(key)) {
				// If current key is a number, treat as array index
				const idx = parseInt(key, 10);
				current[idx] = current[idx] || {};
				current = current[idx];
			} else if (!isLast) {
				current[key] = current[key] || {};
				current = current[key];
			} else {
				current[key] = input.value;
			}
		}

		return result;
	}

	public updateFields(session: string, update: any): Promise<any> {
		const data = this.fieldValueToObject(update);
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

	public async getAdvisors(): Promise<iCompassAdvisor[]> {
		// return await ["Ben","Jill","Jake","Joel","Joe","Victoria","Jessica","Cole","April",];
		return firstValueFrom(
			this.api.getAdvisors()
				.pipe(map((rs: any) => rs["data"]))
			);
	}

	public executeStepFunctions(params: {
		client_email?: string;
		client_id?: string;
		orion_key?: string;
		meeting_id?: string;
		skip_orion?: boolean;
		trigger_type?: string;
	}): Promise<any> {
		return firstValueFrom(this.api.executeStepFunctions(params));
	}

}
