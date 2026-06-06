from models.member import Member


class MemberService:
    @staticmethod
    def list_members(search=None, page=1, per_page=20):
        return Member.get_all(search=search, page=page, per_page=per_page)

    @staticmethod
    def get_member(member_id):
        return Member.get_by_id(member_id)

    @staticmethod
    def create_member(data):
        existing = Member.get_by_card_number(data.get('card_number', ''))
        if existing:
            return None, "会员卡号已存在"

        member_id = Member.create(
            card_number=data['card_number'],
            name=data['name'],
            gender=data.get('gender'),
            phone=data.get('phone'),
            email=data.get('email'),
            address=data.get('address'),
            membership_type=data.get('membership_type', 'regular'),
            max_borrow_limit=int(data.get('max_borrow_limit', 5))
        )
        return member_id, None

    @staticmethod
    def update_member(member_id, data):
        member = Member.get_by_id(member_id)
        if not member:
            return False, "会员不存在"

        if 'card_number' in data and data['card_number'] != member['card_number']:
            existing = Member.get_by_card_number(data['card_number'])
            if existing and existing['id'] != member_id:
                return False, "会员卡号已存在"

        Member.update(member_id, **data)
        return True, None

    @staticmethod
    def delete_member(member_id):
        member = Member.get_by_id(member_id)
        if not member:
            return False, "会员不存在"
        active_borrows = Member.get_active_borrows_count(member_id)
        if active_borrows > 0:
            return False, f"该会员还有{active_borrows}本在借图书，无法删除"
        Member.delete(member_id)
        return True, None

    @staticmethod
    def get_statistics():
        return Member.get_statistics()