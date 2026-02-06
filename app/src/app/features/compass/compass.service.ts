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
		const maxAttempts = 30; // 30 seconds max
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
						return status.status === 'RUNNING';
					}, true)
				)
				.subscribe({
					next: (status) => {
						if (status.status === 'SUCCEEDED') {
							// The status endpoint already includes the result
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

	public updateFields(session: string, data: any): Promise<any> {
		console.log("updating " + session, data);

		return firstValueFrom(this.api.compassUpdate(session, data));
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