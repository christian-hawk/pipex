import { IObjectKeys } from "@app/shared/_general";

export interface iCompassAdvisor extends IObjectKeys {
	userId?: string;
	displayName?: string;
	selected?: boolean;
}

export interface iCompassMeeting extends IObjectKeys {
	id?: string;
	date?: string;
	attendees?: Array<iCompassAdvisor>;
	preparedBy?: Array<iCompassAdvisor>;
	reviewedBy?: iCompassAdvisor;
	nextMeeting?: {
		date?: string;
		topic?: string;
		notes?: string;
	};
	totalFocusMeetings?: number;
	wealthCoachingAnniversary?: string;
	housekeepingList?: Array<{
		item?: string;
		status?: string;
		dueDate?: string;
	}>;
	teamNotes?: string;
}

export interface iCompassClient extends IObjectKeys {
	id?: string;
	firstName?: string;
	lastName?: string;
	email?: string;
	dateOfBirth?: string;
	dateOfRetirement?: string;
	age?: number;
	ageAtRetirement?: number;
	isVulnerable?: boolean;
	hasCapacityIssues?: boolean;
	isBeingExploited?: boolean;
	vulnerabilityNotes?: string;
	isTaxSensitive?: boolean;
	date?: string;
}

export interface iCompassIncome extends IObjectKeys {
	lastDiscussedDate?: string;
	currentIncomeYears?: number;
	desiredIncomeYears?: number;
	withdrawalRate10YearPercentage?: number;
	incomeNeedTravel?: number;
	otherGoalsAndNotes?: string;
	explanation?: string;
	wealthCoachNotes?: string;
	opportunities?: Array<{
		type?: string;
		description?: string;
		amount?: number;
		accountId?: string;
	}>;
	comfortSpectrum?: {
		isOnFile?: boolean;
		isInAlignment?: boolean;
	};
	referencedDocuments?: Array<{
		name?: string;
		uri?: string;
		type?: string;
	}>;
}

export interface iCompassEstate extends IObjectKeys {
	hasPlan?: boolean;
	isManagedByEvexia?: boolean;
	areDocumentsOnFile?: boolean;
	lastBeneficiaryReviewDate?: string;
	notes?: string;
	powerOfAttorney?: {
		hasFinancialPOA?: boolean;
		financialPOAName?: string;
		hasHealthcarePOA?: boolean;
		healthcarePOAName?: string;
		status?: string;
		isOnFileWithEvexia?: boolean;
		isOnFileWithCustodian?: boolean;
	};
	trustedContacts?: Array<{
		personId?: string;
		name?: string;
		relationship?: string;
		phone?: string;
		isInSchwab?: boolean;
	}>;
	estateDocsLocation?: string;
	beneficiariesText?: string;
}

export interface iCompass extends IObjectKeys {
	id?: string;
	meeting?: iCompassMeeting;
	household?: {
		id?: string;
		clients?: iCompassClient[];
		accounts?: Array<{
			id?: string;
			name?: string;
			balance?: number;
			allocation?: {
				incomePercent?: number;
				growthPercent?: number;
				reservePercent?: number;
			};
			cumulativeDistributions?: number;
			incomeYearsSustain?: number;
			beneficiaries?: Array<{
				personId?: string;
				name?: string;
				relationship?: string;
				percentage?: number;
			}>;
		}>;
		estatePlan?: iCompassEstate;
		incomeDepartment?: iCompassIncome;
		netWorth?: {
			amount?: number;
			asOfDate?: string;
		};
		riskProfile?: string;
		mortality?: string;
		primaryResidenceValue?: number;
		financialGoals?: string;
		isEvexiaAccountingClient?: boolean;
		hasPermissionToShareWithAccountant?: boolean;
		permissionToShareDate?: string;
		taxAndAccountingNotes?: string;

		// Additional fields for data validation (from Redtail/Orion)
		contactInfo?: {
			phone?: string;
			address?: string;
			clientSince?: string;
		};
		emergencyContact?: {
			name?: string;
			relationship?: string;
			phone?: string;
		};
		professionalTeam?: {
			cpaName?: string;
			attorneyName?: string;
			insuranceAgent?: string;
		};
		servicing?: {
			lastReviewDate?: string;
			nextReviewDate?: string;
		};
		tags?: string[];
		category?: string;

		// Phase 2: Advisor and demographic fields
		maritalStatus?: string;
		gender?: string;
		referredBy?: string;
		servicingAdvisor?: string;
		writingAdvisor?: string;
	};
	status?: string;
	lastMeetingRecap?: {
		whatTheyDid?: string[];
		whatEvexiaDid?: string[];
		documentsRequested?: string[];
	};
	meetingAgenda?: Array<{
		topicNumber?: number;
		title?: string;
		notesToWealthCoach?: string;
		teamNotes?: string;
	}>;
	createdAt?: string;
	updatedAt?: string;
	finalizedAt?: string;
}
