import { Injectable } from '@angular/core';
import { ClientsApi } from './clients.api';
import { iClient } from './client.interface';
import { map } from 'rxjs';

@Injectable({
	providedIn: 'root',
})
export class ClientsService {

	constructor(
		private api: ClientsApi,
	) { }

	private dataToClient(data: any): iClient {
		return {
			id: data["id"],
			name: data["name"],
			email: data["email"],
			AUM: data["AUM"],
			risk_profile: data["risk_profile"],
			advisor: data["advisor"],
			last_meeting: data["last_meeting"],
			date_of_birth: data["date_of_birth"],
			accounts: data["accounts"],
		};
	}

	public getClients() {
		return this.api.getClients()
			.pipe(
				map(rs => rs.map((c: any) => this.dataToClient(c)))
			);
	}

	public getRandomClient(): iClient {
		const mockClients: iClient[] = [
			{ id: '1', name: 'John Doe', email: 'john.doe@example.com', AUM: 1000000, risk_profile: 'Moderate', advisor: 'Alice', last_meeting: '2023-01-15', date_of_birth: '1980-05-20', accounts: 2 },
			{ id: '2', name: 'Jane Smith', email: 'jane.smith@example.com', AUM: 2500000, risk_profile: 'Aggressive', advisor: 'Bob', last_meeting: '2023-02-20', date_of_birth: '1992-08-12', accounts: 3 },
			{ id: '3', name: 'Peter Jones', email: 'peter.jones@example.com', AUM: 500000, risk_profile: 'Conservative', advisor: 'Alice', last_meeting: '2023-03-10', date_of_birth: '1975-11-30', accounts: 1 },
			{ id: '4', name: 'Mary Williams', email: 'mary.williams@example.com', AUM: 3000000, risk_profile: 'Aggressive', advisor: 'Charlie', last_meeting: '2023-04-05', date_of_birth: '1988-03-15', accounts: 5 },
			{ id: '5', name: 'David Brown', email: 'david.brown@example.com', AUM: 750000, risk_profile: 'Moderate', advisor: 'Bob', last_meeting: '2023-05-12', date_of_birth: '1995-07-22', accounts: 2 }
        ];
		const randomIndex = Math.floor(Math.random() * mockClients.length);
		return mockClients[randomIndex];
	}

}
