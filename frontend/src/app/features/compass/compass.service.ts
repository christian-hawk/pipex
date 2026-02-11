import { Injectable } from '@angular/core';
import { CompassApi } from './compass.api';
import { firstValueFrom, Observable, interval, switchMap, takeWhile, tap } from 'rxjs';

@Injectable({
	providedIn: 'root',
})
export class CompassService {
	private executionId?: string;

	constructor (
		private api: CompassApi,
	) { }

	public createCompass(activityId: string): Promise<any> {
		return firstValueFrom(this.api.createCompass(activityId));
	}

	public async executeStepFunctions(params: {
		client_email?: string;
		client_id?: string;
		orion_key?: string;
		meeting_id?: string;
	}): Promise<any> {
		// Start the Step Functions execution
		const execution = await firstValueFrom(this.api.executeStepFunctions(params));
		this.executionId = execution.execution_id;
		
		if (!this.executionId) {
			throw new Error('No execution ID returned from Step Functions');
		}
		
		// Poll for completion
		return this.pollExecutionStatus(this.executionId);
	}

	private async pollExecutionStatus(executionId: string): Promise<any> {
		const maxAttempts = 60; // 60 seconds max
		let attempts = 0;

		return new Promise((resolve, reject) => {
			const subscription = interval(1000) // Poll every second
				.pipe(
					switchMap(() => this.api.getExecutionStatus(executionId)),
					takeWhile((status) => {
						attempts++;
						if (attempts >= maxAttempts) {
							throw new Error('Execution timeout');
						}
						// Keep polling while PENDING or RUNNING
						return status.status === 'RUNNING' || status.status === 'PENDING';
					}, true)
				)
				.subscribe({
					next: (status) => {
						if (status.status === 'SUCCEEDED') {
							resolve(status.result);
						} else if (status.status === 'FAILED') {
							reject(new Error(status.error || 'Execution failed'));
						}
					},
					error: (err) => {
						subscription.unsubscribe();
						reject(err);
					},
					complete: () => {
						subscription.unsubscribe();
					}
				});
		});
	}

	/**
	 * Converts a field path and value to an object with the path as the key.
	 * Example: { field: "meeting.household.clients[0].lastName", value: "Smither" }
	 *   => { "meeting.household.clients[0].lastName": "Smither" }
	 */
	public fieldValueToObject(input: { field: string; value: any }): Record<string, any> {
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
		// If update is already an object (from auto-save), use it directly
		// Otherwise convert field/value format to object
		const data = update.field ? this.fieldValueToObject(update) : update;
		console.log("updating " + session, data);
		return new Promise((resolve, reject) => {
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
		// TODO: Replace with real API call when backend endpoint is ready
		return await ["Ben","Jill","Jake","Joel","Joe","Victoria","Jessica","Cole","April",];
		// return firstValueFrom(this.api.getAdvisors());
	}

}